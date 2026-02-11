import copy
import time
from primitives import MyPriorityMutex

class ResourceManager:
    def __init__(self, total_resources, logger):
        self.total = list(total_resources)
        self.available = list(total_resources)
        self.logger = logger
        
        self.max_claim = {} 
        self.allocation = {}
        
        self.lock = MyPriorityMutex(self.logger)


    def register_process(self, pid, max_claim_vector):
        """
        Register a new process and its maximum claim.
        """
        self.lock.acquire()
        try:
            self.max_claim[pid] = list(max_claim_vector)
            self.allocation[pid] = [0] * len(max_claim_vector)
        finally:
            self.lock.release()

    def request_resources(self, pid, request_vector):
        """
        Request resources. 
        MUST check for Safety (Banker's Algo) before granting.
        Return True if granted, False if denied (unsafe).
        """
        self.lock.acquire()
        try:

            need = []
            for i in range(len(request_vector)):
                need.append(self.max_claim[pid][i] - self.allocation[pid][i])

            if any(request_vector[i] > need[i] for i in range(len(request_vector))):
                return False

            if any(request_vector[i] > self.available[i] for i in range(len(request_vector))):
                return False

            # tentative allocation
            for i in range(len(request_vector)):
                self.available[i] -= request_vector[i]
                self.allocation[pid][i] += request_vector[i]
            
            if self._can_allocate_safely(pid, request_vector):
                self.logger.log_event("ALLOC", pid, f"GRANTED {request_vector}")
                return True
            else:
                # rollback
                for i in range(len(request_vector)):
                    self.available[i] += request_vector[i]
                    self.allocation[pid][i] -= request_vector[i]

                self.logger.log_event("ALLOC", pid, "DENIED (Unsafe)")
                return False
            
        finally:
            self.lock.release()
        

    def release_resources(self, pid, release_vector):
        """
        Release resources back to the pool.
        """
        self.lock.acquire()
        try:
            for i in range(len(release_vector)):
                self.allocation[pid][i] -= release_vector[i]
                self.available[i] += release_vector[i]

        finally:
            self.lock.release()
    

    def execute_long_kernel_task(self, pid, duration):
        self.lock.acquire()
        try:
            self.logger.log_event("BUSY", pid, "Kernel executing long task")
            time.sleep(duration)
        finally:
            self.lock.release()



    def _can_allocate_safely(self, pid, request_vector):
        """
        The Banker's Safety Algorithm.
        """
        Work = copy.deepcopy(self.available)
        Allocation = copy.deepcopy(self.allocation)
        Finish = {p: False for p in self.max_claim}

        while True:
            progress = False
            for p in self.max_claim:
                if not Finish[p]:
                    need = []
                    for i in range(len(Work)):
                         need.append(self.max_claim[p][i] - Allocation[p][i])

                    if all(need[i] <= Work[i] for i in range(len(Work))):
                        for i in range(len(Work)):
                            Work[i] += Allocation[p][i]
                        Finish[p] = True
                        progress = True
            if not progress:
                break

        return all(Finish.values())