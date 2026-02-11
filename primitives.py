import threading

class MySemaphore:
    """
    A counting semaphore.
    """
    def __init__(self, initial=1):
        self.count = initial
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
        

    def acquire(self):
        """P operation"""
        with self.cond:
            while self.count == 0:
                self.cond.wait()
            self.count -= 1
       

    def release(self):
        """V operation"""
        with self.cond:
            self.count += 1
            self.cond.notify()
      

class MyPriorityMutex:
    """
    A Mutex that implements the Priority Inheritance Protocol (PIP).
    """
    def __init__(self, logger=None):
        self.owner = None
        self.logger = logger
        self.waiting = []
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
        
        
    def acquire(self):
        """
        Acquire the lock.
        """
        current = threading.current_thread()
        with self.cond:
            if self.owner is None:
                self.owner = current
                return
        
            if current.priority > self.owner.priority:
                if self.logger:
                    self.logger.log_event("PIP-BOOST",self.owner.name,f"Inherited priority {current.priority}"
                    )
                
                self.owner.boost_priority(current.priority)
            
            self.waiting.append(current)

            while self.owner is not None:
                self.cond.wait()

            self.waiting.remove(current)
            self.owner = current

    

    def release(self):
        """
        Release the lock.
        """
        with self.cond:
            if self.owner != threading.current_thread():
                raise RuntimeError("Mutex released by non-owner")

            self.owner.restore_priority()
            self.owner = None
            self.cond.notify_all()
      
        

class MyBarrier:
    """
    A synchronization barrier.
    """
    def __init__(self, count):
        self.threshold = count
        self.arrived = 0
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
       
        

    def wait(self):
        with self.cond:
            self.arrived += 1
            if self.arrived < self.threshold:
                self.cond.wait()
            else:
                self.arrived = 0
                self.cond.notify_all()