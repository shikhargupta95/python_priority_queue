'''
Motivation:
The native heapq module being implemented with the intention of providing heaps as a data structure has some
innate implementation problems with edge cases of priority queues. To fix these fundamental problems, we implemented a
dedicated module keeping priority queues in mind.

Implementation:
The data structure thus implemented uses heaps as the parent data structure and works much the same way. However, our implementation
does include a toned down version of the pop operation as well, so as to cater specifically to the edge case of priority queue. Moreover,
the method naming is kept in sync with the Priority Queue module of python so as to involve minimal changes in the code. The pop operation
may consume O(n) cycles in the worst case (due to it calling heapify) but ensuring the queue behaviour of the items
with the same priority. Moreover, unlike the python module the sorting of the heap structure is totally based on the priority of the items
and the values have no effect on the ordering of the elements. Also, unlike the native python implemention this implementation supports values
which can be incomparable objects (objects for which __le__, __lt__, __ge__, __gt__ methods are not implemented), as the values do not play any
role in the comparison.

Usage:
A priority queue can be initialized using an existing list or can be built up from and empty list. If initializing from an existing list,
it is to be noted every element in the list should be a two value tuple where the first element signifies the priority and the latter the value.
There is no restriction on the type of values that can be stored in the Queue.
The priority queue can be initialized as follows:

    >>> x = [(0, 1), (0,2), (0,3)]
    >>> my_pq = PQ(x) # Coverts the list of tuples x into PQ

OR

    >>> my_pq = PQ() # Initializes an empty PQ

The following operations are currently supported:
* empty - Check if the queue is empty or not.
* peek - return the root element of the queue without removing it.
* put - to insert an item into the queue
* get - to pop the element with the minimum priority (root of the queue; uses the optimal pop technique)
* get_pq - suboptimal pop operation.
* get_and_put - Pops the minimum element in the queue and insert the item passed in the param. (Uses suboptimal pop technique;)
* increase_key - Increases (or decreases for negative value) the value of a key at specified position by a specified constant value.
* increase_all - Increases (or decreases for negative value) the value of all keys by a specified constant value.
* delete_key - delete a key at a given position
* merge (through + and += operators) - merges two heaps similar to + and += operators;
* equality comparison (through == operator) - checks if the two heaps are equal or not. Two heaps are said to be equal,
    iff all elements and their priorities are equal in both heaps.

'''

# TODO: Add support for max heap.

class PQStruct:
    '''
    Abstract structure to hold the items of the Priority Queue
    '''
    def __init__(self, data):
        self.priority = data[0]
        self.value = data[1]

    def __eq__(self, other):
        if self.priority == other.priority and self.value == other.value:
            return True
        else:
            return False

    def __gt__(self, other):
        if self.priority > other.priority:
            return True
        else:
            return False

    def __ge__(self, other):
        if self.priority >= other.priority:
            return True
        else:
            return False

    def __lt__(self, other):
        if self.priority < other.priority:
            return True
        else:
            return False

    def __le__(self, other):
        if self.priority <= other.priority:
            return True
        else:
            return False

    def __add__(self, other):
        return PQStruct((self.priority+other, self.value))

    def __iadd__(self, other):
        self.priority += other
        return self

    def __repr__(self):
        return "({}, {})".format(self.priority, self.value)

    def __str__(self):
        return "(priority={}, value={})".format(self.priority, self.value)

    def returnable(self):
        return self.priority, self.value


class PQ:

    def __init__(self, heap=None):
        if heap:
            self.heap = self.__init_heap(heap)
            self.__heapify()
        else:
            self.heap = []

    def __init_heap(self, heap):
        heap = [PQStruct(item) if not isinstance(item, PQStruct) else item for item in heap]
        return heap

    def empty(self):
        '''
        Checks if the queue is empty or not
        '''
        return True if len(self.heap) == 0 else False

    def peek(self):
        '''
        Method to check the root element of the queue without deleting.
        '''
        if self.heap:
            item = self.heap[0]
            return item.returnable()

    def __heapify(self):
        max_index = len(self.heap)
        for i in range(max_index//2, 0, -1):
            self._siftup(i-1)

    '''
    Using a sub-optimal pop functionality to ensure the queue behaviour for equal priority
    The problem with using the optimal behaviour for equal priorities can be explained using the following scenario:
    Suppose there exist 3 (or more) items with the common highest priority, and an item is popped and re-inserted  with 
    the same priority in every iteration. In this case the expected behaviour should be to give chance to all the items one
    after the other, but since in the optimal implementation the element that is removed would be replaced in the heap by the
    last item and the item would not shuffle down since it has the common highest priority, once the popped element is re-inserted
    after processing, it will occupy the last slot and consequently the top slot in the next run, which means that any other item 
    apart from these would be starved unless they are removed permanently. 
    Hence, only use the optimized get call if you're sure that there would be no such scenario arising, or that any two processes may
    not run indefinitely
    '''

    def get_pq(self):
        '''
        Suboptimal implementation of pop operation, maintaining the FIFO property of the queue.
        '''
        return_item = self.heap.pop(0)
        self.__heapify()
        return return_item.returnable()

    def get(self):
        '''
        Optimal implementation of pop operation.
        '''
        last_item = self.heap.pop()
        if self.heap:
            return_item = self.heap[0]
            self.heap[0] = last_item
            self._siftup(0)
            return return_item.returnable()
        return last_item.returnable()

    def get_and_put(self, item):
        '''
        Method to pop and return the first element, followed by insertion of a new element. Saves on an extra cycle for insert.
        Note: Uses, sub-optimal delete operation.
        '''
        return_item = self.heap.pop(0)
        item = PQStruct(item)
        self.heap.append(item)
        self.__heapify()
        return return_item.returnable()

    def increase_all(self, constant):
        '''
        Method to alter the priority of all the elements in PQ.
        Since the structure of heap would not be altered if every element of the heap is incremented or decremented by
        a constant value, we do not need to perform the heapify operation after this operation.
        It is to be noted that the operation utilises the property that heaps are implemented using lists and is not done
        using native heap operations.
        Complexity : O(n)
        :param constant: float, the value to be added to the priorities of all the elements. (pass -ve values for decrement
                                operation.
        :return : None
        '''
        for item in self.heap:
            item += constant

    def increase_key(self, pos, constant):
        '''
        Mehod to change to priority of an element at position p.
        Note:
            1. item may not remain at the same position after the change.
            2. the implementation uses 0 indexed heaps.
            3. Complexity: O(n) - to account for the reshuffling.
        :param pos: int, the position of the element in the PQ whose priority is to be changed.
        :param constant: float, the value to be added to the priorities of all the elements. (pass -ve values for decrement
                                operation.
        '''
        self.heap[pos] += constant
        self.__heapify()

    def put(self, item):
        '''
        Implementation of Insert operation.
        '''
        item = PQStruct(item)
        self.heap.append(item)
        self._siftdown()

    def delete_key(self, pos):
        '''
        Delete an item at a given position in the Queue.
        Note:
            1. the delete_key operation may not be stable.
            2. the implementation uses 0 indexed heaps.
            3. Complexity: O(lg n)\
        :param pos: int, the position of the element to be deleted.
        '''
        # To support negative indexing
        if pos < 0:
            pos = len(self.heap) + pos
        if (pos + 1) == len(self.heap):
            self.heap.pop()
        elif pos < len(self.heap):
            last_item = self.heap.pop()
            self.heap[pos] = last_item
            self._siftup(pos)
        else:
            raise IndexError("Position specified is out of range")

    def _siftup(self, pos):
        end_pos = len(self.heap)
        min_priority = pos
        left_child = 2*pos + 1
        right_child = 2*pos + 2

        if left_child < end_pos and self.heap[left_child] < self.heap[pos]:
            min_priority = left_child
        if right_child < end_pos and self.heap[right_child] < self.heap[min_priority]:
            min_priority = right_child

        if min_priority != pos:
            value = self.heap[min_priority]
            self.heap[min_priority] = self.heap[pos]
            self.heap[pos] = value
            self._siftup(min_priority)

    def _siftdown(self):
        new_item_pos = len(self.heap) - 1
        parent_pos = (new_item_pos - 1)//2
        while parent_pos >= 0:
            if self.heap[new_item_pos] < self.heap[parent_pos]:
                new_item = self.heap[new_item_pos]
                self.heap[new_item_pos] = self.heap[parent_pos]
                self.heap[parent_pos] = new_item
                new_item_pos = parent_pos
                parent_pos = (parent_pos - 1)//2
                continue
            break

    def __str__(self):
        value = [str(item) for item in self.heap]
        return ",".join(value)

    def __repr__(self):
        value = [repr(item) for item in self.heap]
        return ",".join(value)

    def __add__(self, other):
        new_heap = PQ(self.heap + other.heap)
        return new_heap

    def __iadd__(self, other):
        self.heap += other.heap
        self.__heapify()
        return self

    def __eq__(self, other):
        if not len(self.heap) == len(other.heap):
            return False
        return all([self.heap[index] == other.heap[index] for index in range(len(self.heap))])

    def __len__(self):
        return len(self.heap)
