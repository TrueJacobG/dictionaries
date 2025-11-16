from .dictionaries import DictionaryChainingAlgorithm, DictionaryOpenAddressingAlgorithm, CompexityResult, MAX_DICT_SIZE, measure_median_complexity, random_unique_values, get_random_value_from_list_and_remove

import pytest

class TestCompexityResult:
    def test_initialization(self):
        result = CompexityResult(5, 42)
        assert result.complexity == 5
        assert result.result == 42
    
    def test_initialization_with_none(self):
        result = CompexityResult(10, None)
        assert result.complexity == 10
        assert result.result is None


class TestDictionary:
    def test_get_key_from_value(self):
        dictionary = DictionaryChainingAlgorithm()
        assert dictionary.get_key_from_value(100, 10) == 0
        assert dictionary.get_key_from_value(105, 10) == 5
        assert dictionary.get_key_from_value(23, 10) == 3


class TestDictionaryChainingAlgorithm:   
    @pytest.fixture
    def small_dict(self):
        return DictionaryChainingAlgorithm(dict_size=10)
    
    @pytest.fixture
    def populated_dict(self, small_dict):
        values = [5, 15, 25, 7, 17]
        for val in values:
            small_dict.insert(val)
        return small_dict

    def test_initialization(self):
        dictionary = DictionaryChainingAlgorithm(dict_size=20)
        assert dictionary.dict_size == 20
        assert len(dictionary.table) == 20
        assert all(bucket == [] for bucket in dictionary.table)
        assert dictionary.number_of_elements_in_dict == 0
    
    def test_insert_single_value(self, small_dict):
        key = small_dict.insert(42)
        assert key == 2  # 42 % 10 = 2
        assert 42 in small_dict.table[2]
        assert small_dict.number_of_elements_in_dict == 1
    
    def test_insert_multiple_values_same_key(self, small_dict):
        # All these values hash to key 5
        small_dict.insert(5)
        small_dict.insert(15)
        small_dict.insert(25)
        
        assert len(small_dict.table[5]) == 3
        assert 5 in small_dict.table[5]
        assert 15 in small_dict.table[5]
        assert 25 in small_dict.table[5]
        assert small_dict.number_of_elements_in_dict == 3
    
    def test_insert_multiple_values_different_keys(self, small_dict):
        small_dict.insert(1)
        small_dict.insert(2)
        small_dict.insert(3)
        
        assert 1 in small_dict.table[1]
        assert 2 in small_dict.table[2]
        assert 3 in small_dict.table[3]
        assert small_dict.number_of_elements_in_dict == 3
    
    def test_find_existing_value(self, populated_dict):
        result = populated_dict.find(15)
        assert result.result == 15
        assert result.complexity >= 1
    
    def test_find_non_existing_value(self, populated_dict):
        result = populated_dict.find(999)
        assert result.result is None
        assert result.complexity >= 0
    
    def test_find_in_empty_dict(self, small_dict):
        result = small_dict.find(42)
        assert result.result is None
        assert result.complexity == 0
    
    def test_find_complexity_increases_with_collisions(self, small_dict):
        small_dict.insert(5)
        small_dict.insert(15)
        small_dict.insert(25)
        
        result = small_dict.find(25)
        assert result.result == 25
        assert result.complexity == 3
    
    def test_delete_existing_value(self, populated_dict):
        initial_count = populated_dict.number_of_elements_in_dict
        result = populated_dict.delete(15)
        
        assert result == 15
        assert populated_dict.number_of_elements_in_dict == initial_count - 1
        assert 15 not in populated_dict.table[5]
    
    def test_delete_non_existing_value(self, populated_dict):
        initial_count = populated_dict.number_of_elements_in_dict
        result = populated_dict.delete(999)
        
        assert result is None
        assert populated_dict.number_of_elements_in_dict == initial_count
    
    def test_delete_from_empty_dict(self, small_dict):
        result = small_dict.delete(42)
        assert result is None
        assert small_dict.number_of_elements_in_dict == 0
    
    def test_delete_maintains_other_values_in_bucket(self, small_dict):
        small_dict.insert(5)
        small_dict.insert(15)
        small_dict.insert(25)
        
        small_dict.delete(15)
        
        assert 5 in small_dict.table[5]
        assert 25 in small_dict.table[5]
        assert 15 not in small_dict.table[5]


class TestDictionaryOpenAddressingAlgorithm:
    @pytest.fixture
    def small_dict(self):
        return DictionaryOpenAddressingAlgorithm(dict_size=10)
    
    @pytest.fixture
    def populated_dict(self, small_dict):
        values = [5, 15, 7]
        for val in values:
            small_dict.insert(val)
        return small_dict
    

    def test_initialization(self):
        dictionary = DictionaryOpenAddressingAlgorithm(dict_size=20)
        assert dictionary.dict_size == 20
        assert len(dictionary.table) == 20
        assert all(slot is None for slot in dictionary.table)
        assert dictionary.number_of_elements_in_dict == 0
    
    def test_insert_single_value(self, small_dict):
        key = small_dict.insert(42)
        assert key == 2  # 42 % 10 = 2
        assert small_dict.table[2] == 42
        assert small_dict.number_of_elements_in_dict == 1
    
    def test_insert_with_collision_linear_probing(self, small_dict):
        small_dict.insert(5)
        assert small_dict.table[5] == 5
        
        key = small_dict.insert(15)
        assert key == 6  # Next available slot
        assert small_dict.table[6] == 15
        assert small_dict.number_of_elements_in_dict == 2
    
    def test_insert_wraps_around(self):
        dictionary = DictionaryOpenAddressingAlgorithm(dict_size=5)
        dictionary.table[3] = 100
        dictionary.table[4] = 200
        dictionary.number_of_elements_in_dict = 2
        
        key = dictionary.insert(3)
        assert key == 0
        assert dictionary.table[0] == 3
    
    def test_insert_full_dictionary_raises_exception(self):
        dictionary = DictionaryOpenAddressingAlgorithm(dict_size=3)
        dictionary.insert(1)
        dictionary.insert(2)
        dictionary.insert(3)
        
        with pytest.raises(Exception, match="Dictionary is full"):
            dictionary.insert(4)
    
    def test_find_existing_value(self, populated_dict):
        result = populated_dict.find(15)
        assert result.result == 15
        assert result.complexity >= 1
    
    def test_find_non_existing_value(self, populated_dict):
        result = populated_dict.find(999)
        assert result.result is None
    
    def test_find_in_empty_dict(self, small_dict):
        result = small_dict.find(42)
        assert result.result is None
        assert result.complexity == 0
    
    def test_find_with_linear_probing(self, small_dict):
        small_dict.insert(5)
        small_dict.insert(15)
        
        result = small_dict.find(15)
        assert result.result == 15
        assert result.complexity == 2
    
    def test_delete_existing_value(self, populated_dict):
        initial_count = populated_dict.number_of_elements_in_dict
        result = populated_dict.delete(15)
        
        assert result == 15
        assert populated_dict.number_of_elements_in_dict == initial_count - 1
        assert populated_dict.table[6] is None
    
    def test_delete_non_existing_value(self, populated_dict):
        initial_count = populated_dict.number_of_elements_in_dict
        result = populated_dict.delete(999)
        
        assert result is None
        assert populated_dict.number_of_elements_in_dict == initial_count
    
    def test_delete_from_empty_dict(self, small_dict):
        result = small_dict.delete(42)
        assert result is None
        assert small_dict.number_of_elements_in_dict == 0
    
    def test_delete_with_wrap_around(self):
        dictionary = DictionaryOpenAddressingAlgorithm(dict_size=5)
        dictionary.table[3] = 3
        dictionary.table[4] = 8
        dictionary.table[0] = 13
        dictionary.number_of_elements_in_dict = 3
        
        result = dictionary.delete(13)
        assert result == 13
        assert dictionary.table[0] is None


class TestHelperFunctions:
    def test_random_unique_values_count(self):
        values = random_unique_values(100, 1, 10000)
        assert len(values) == 100
    
    def test_random_unique_values_uniqueness(self):
        values = random_unique_values(100, 1, 10000)
        assert len(values) == len(set(values))
    
    def test_get_random_value_from_list_and_remove(self):
        values = [1, 2, 3, 4, 5]
        original_length = len(values)
        
        removed_value = get_random_value_from_list_and_remove(values)
        
        assert removed_value in [1, 2, 3, 4, 5]
        assert len(values) == original_length - 1
        assert removed_value not in values
    
    def test_get_random_value_from_single_element_list(self):
        values = [42]
        removed_value = get_random_value_from_list_and_remove(values)
        
        assert removed_value == 42
        assert len(values) == 0

class TestEdgeCases:
    def test_chaining_handles_zero_dict_size(self):
        with pytest.raises(ZeroDivisionError):
            dictionary = DictionaryChainingAlgorithm(dict_size=0)
            dictionary.insert(42)
    
    def test_open_addressing_with_size_one(self):
        dictionary = DictionaryOpenAddressingAlgorithm(dict_size=1)
        dictionary.insert(42)
        
        with pytest.raises(Exception, match="Dictionary is full"):
            dictionary.insert(43)
    
    def test_negative_values(self):
        dictionary = DictionaryChainingAlgorithm(dict_size=10)
        dictionary.insert(-5)
        
        result = dictionary.find(-5)
        assert result.result == -5
    
    def test_large_values(self):
        dictionary = DictionaryChainingAlgorithm(dict_size=100)
        large_value = 999_999_999
        dictionary.insert(large_value)
        
        result = dictionary.find(large_value)
        assert result.result == large_value
    
    def test_many_collisions_chaining(self):
        dictionary = DictionaryChainingAlgorithm(dict_size=1)
        for i in range(100):
            dictionary.insert(i)
        
        assert dictionary.number_of_elements_in_dict == 100
        assert len(dictionary.table[0]) == 100