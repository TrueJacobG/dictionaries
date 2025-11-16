from .algorithm import Algorithm
from .graph import Graph
from random import randint

# DICTIONARIES & HASHING
# without duplicates

# ----- HELPERS -----

class CompexityResult:
    def __init__(self, complexity: int, result: int | None):
        self.complexity: int = complexity
        self.result: int | None = result

MAX_DICT_SIZE = 1_000

def random_unique_values(number_of_values: int, fromInt: int, toInt: int) -> list[int]:
    values = set()
    while len(values) < number_of_values:
        values.add(randint(fromInt, toInt))
    return list(values)

def get_random_value_from_list_and_remove(values: list[int]) -> int:
    index = randint(0, len(values) - 1)
    return values.pop(index)


# ----- DICTIONARIES -----

class Dictionary(Algorithm):
    def __init__(self, name: str):
        super().__init__(name)
        self.number_of_elements_in_dict = 0

    def insert(self, value: int) -> int:
        raise NotImplementedError("This is an ABSTRACT METHOD and must be implemented in subclass")

    def find(self, value: int) -> CompexityResult:
        raise NotImplementedError("This is an ABSTRACT METHOD and must be implemented in subclass")
    
    def delete(self, value: int) -> int | None:
        raise NotImplementedError("This is an ABSTRACT METHOD and must be implemented in subclass")
    
    def get_key_from_value(self, value: int, dict_size: int) -> int:
        return value % dict_size

class DictionaryChainingAlgorithm(Dictionary):
    def __init__(self, name = "Dictionary Chaining Algorithm", dict_size: int = MAX_DICT_SIZE):
        super().__init__(name)
        # generate table with empty lists
        self.dict_size = dict_size
        self.table: list[list[int]] = [[] for _ in range(dict_size)]

    def insert(self, value: int) -> int:
        key = self.get_key_from_value(value, self.dict_size)
        self.table[key].append(value)
        self.number_of_elements_in_dict += 1
        return key
    
    def find(self, value: int) -> CompexityResult:
        key = self.get_key_from_value(value, self.dict_size)
        complexity = 0
        result = None
        for v in self.table[key]:
            complexity += 1
            if v == value:
                result = value
        
        return CompexityResult(complexity, result)
    
    def delete(self, value: int) -> int | None:
        key = self.get_key_from_value(value, self.dict_size)
        result = None
        for i in range(len(self.table[key])):
            if self.table[key][i] == value:
                # we need to override that element with the last one and pop the last one
                result = self.table[key][i]
                self.table[key][i] = self.table[key][-1]
                self.table[key].pop()
                break
        
        if result is not None:
            self.number_of_elements_in_dict -= 1
        return result

class DictionaryOpenAddressingAlgorithm(Dictionary):
    def __init__(self, name = "Dictionary Open Addressing Algorithm", dict_size: int = MAX_DICT_SIZE):
        super().__init__(name)
        self.dict_size = dict_size
        self.table: list[int | None] = [None] * dict_size

    def insert(self, value: int) -> int:
        key = self.get_key_from_value(value, self.dict_size)
        original_key = key
        while self.table[key] is not None:
            # next key, until we find an empty spot OR we looped through the whole table
            key = (key + 1) % self.dict_size
            if key == original_key:
                raise Exception("Dictionary is full")
        self.table[key] = value
        self.number_of_elements_in_dict += 1
        return key
    
    def find(self, value: int) -> CompexityResult:
        key = self.get_key_from_value(value, self.dict_size)
        original_key = key
        complexity = 0
        result = None
        while self.table[key] is not None:
            complexity += 1
            if self.table[key] == value:
                result = value
                break
            key = (key + 1) % self.dict_size
            if key == original_key:
                break
        
        return CompexityResult(complexity, result)
    
    def delete(self, value: int) -> int | None:
        key = self.get_key_from_value(value, self.dict_size)
        original_key = key
        result = None
        while self.table[key] is not None:
            if self.table[key] == value:
                result = self.table[key]
                self.table[key] = None  # delete
                break
            key = (key + 1) % self.dict_size
            if key == original_key:
                break
        
        if result is not None:
            self.number_of_elements_in_dict -= 1
        return result


# ----- MAIN FUNCTION -----

def different_dict_sizes():
    # graphs for different dictionary sizes
    dca_algos = []
    doaa_algos = []
    for dict_size in range(10, 101, 20):
        dictionary_chaining_algorithm = DictionaryChainingAlgorithm(f"DCA - {dict_size}", dict_size)
        dictionary_open_addressing_algorithm = DictionaryOpenAddressingAlgorithm(f"DOAA - {dict_size}",dict_size)

        unique_values = random_unique_values(dict_size * 100 * 2, 1, 10_000_000)
        for _ in range(dict_size):
            measure_median_complexity(dictionary_chaining_algorithm, unique_values)
            measure_median_complexity(dictionary_open_addressing_algorithm, unique_values)

        dca_algos.append(dictionary_chaining_algorithm)
        doaa_algos.append(dictionary_open_addressing_algorithm)

    dca_graph = Graph(dca_algos)
    dca_graph.draw()
    dca_graph.show("Dictionaries | Chaining algorithm")

    doaa_graph = Graph(doaa_algos)
    doaa_graph.draw()
    doaa_graph.show("Dictionaries | Open addressing algorithm")

    all_algos = dca_algos + doaa_algos
    all_graph = Graph(all_algos)
    all_graph.draw()
    all_graph.show("Dictionaries | DCA vs DOAA")


def measure_median_complexity(dictionary: Dictionary, unique_values: list[int]):
    # measure 10 times and get median
    complexities: list[int] = []
    for _ in range(10):
        value_to_add: int = get_random_value_from_list_and_remove(unique_values)
        dictionary.insert(value_to_add)

        value_to_find: int = get_random_value_from_list_and_remove(unique_values)
        complex: CompexityResult = dictionary.find(value_to_find)

        complexities.append(complex.complexity)

        dictionary.delete(value_to_add)

    complexities.sort()
    number_of_elements_in_dict = dictionary.number_of_elements_in_dict
    complexity: int = complexities[len(complexities) // 2]  # median
    # INFO
    # x = number of elements in dictionary
    # y = complexity (number of key comparisons)
    dictionary.result.add_measure(number_of_elements_in_dict, complexity, f"{complexity}")

    # after measuring we still need to add one element to keep the size growing
    value_to_add: int = randint(1, 1_000_000)
    dictionary.insert(value_to_add)
    

def the_same_dictionary_size():
    # the same dictionary size
    dictionary_chaining_algorithm = DictionaryChainingAlgorithm("DCA")
    dictionary_open_adressing_algorithm = DictionaryOpenAddressingAlgorithm("DOAA")

    unique_values = random_unique_values(MAX_DICT_SIZE * 100 * 2, 1, 10_000_000)
    for _ in range(MAX_DICT_SIZE):
        measure_median_complexity(dictionary_chaining_algorithm, unique_values)
        measure_median_complexity(dictionary_open_adressing_algorithm, unique_values)

    dca_graph = Graph([dictionary_chaining_algorithm])
    dca_graph.draw()
    dca_graph.show("Dictionaries | Chaining algorithm")

    doaa_graph = Graph([dictionary_open_adressing_algorithm])
    doaa_graph.draw()
    doaa_graph.show("Dictionaries | Open addressing algorithm")

    all_graphs = Graph([dictionary_chaining_algorithm, dictionary_open_adressing_algorithm])
    all_graphs.draw()
    all_graphs.show("Dictionaries | Size vs Complexity")

def main():
    different_dict_sizes()
    the_same_dictionary_size()

if __name__ == "__main__":
    main()