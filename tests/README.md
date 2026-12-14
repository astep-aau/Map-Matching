
The libraries "pytest" and "pytest-mock" are used for testing.

Always structure your tests using the Arrange-Act-Assert pattern.

# Explanation of important pytest concepts 

Even if you understand the fundamentals of testing, you may still struggle to understand the tests, because they use pytest-specific concepts. This section will explain these, so you can easily read the implementation.

## "def test_xxx" and "class TestXXX"

pytest runs all functions that start with "test_". If a test function is located within a class, the class name must start with "Test".

```python
def test_outside_class():
   # Arrange, act, assert
   ...

class TestClass:
   def test_inside_class(self):
      # Arrange, act, assert
      ...
```

## mocker.MagicMock()

"mocker" is a built-in fixture that wraps Python’s standard unittest.mock library so you can replace functions, classes, or objects with controlled fake versions during a test.

"MagicMock" is a specialized class used to replace real objects with flexible "fake" versions during testing. It lets you isolate your code from external dependencies — like databases, APIs, or file systems — while recording how those dependencies are used.

"MagicMock.return_value" defines a single static output returned every time a mock is called, whereas "MagicMock.side_effect" triggers dynamic behavior such as raising exceptions, returning sequential values, or executing a custom function.

```python
def test_example(mocker):
   mocked_car_manufacturer = mocker.MagicMock() # creates a fake car manufacturer
   mocked_car = Car(mocked_car_manufacturer) # uses the fake car manufacturer to create a car
   mocked_car.speed.return_value = 10 # Makes any calls of mocked_car.speed return the value 10
   mocked_car.explode.side_effect = RuntimeError("test") # Makes any calls of the explode function raise an exception
   ...
```

## mocker.patch()

"mocker.patch()" is a fucntion that temporarily replaces a real Python object, function, or class with a fake MagicMock object during a unit test. The cool thing about it is it can act as a replacement for function calls from other modules.

```python
def test_example(mocker):
   # Makes calls to the function "example_function" from the module "example_root_module.example_child_module" return the value 10
   mocker.patch( 
      "example_root_module.example_child_module.example_function",
      return_value=10, 
   )
   # Creates a mock of an object from another module
   mocked_object = mocker.patch("example_root_module.example_child_module.example_object")
   ...
```

## @pytest.fixture

A fixture is a reusable function that sets up data, state, or resources for your tests before they run and cleans them up afterward. Instead of repeating setup code inside every test, you define a fixture once and pass it into your tests by name.

```python
# Definition of the fixture
@pytest.fixture
def mocked_car(mocker):
   mocked_car_manufacturer = mocker.MagicMock()
   return Car(mocked_car_manufacturer)

# Usage of the fixture in a test
def test_1(mocked_car): # uses the mocked car as parameter
   mocked_car.explode()
   ...

# Usage of the fixture in another test
def test_2(mocked_car): # also uses the mocked car as parameter
   mocked_car.drive()
   ...
```

In a pytest fixture, "yield" splits the fixture into two phases:
- Setup (before yield) — code that runs before the test(s) using this fixture execute.
- Teardown (after yield) — code that runs after the test(s) finish.

```python
# Example of using yield to provide a database connection and then close it after all tests finish
@pytest.fixture
def example_database_connection():
   connection = database_connection_function()
   try:
      yield connection
   finally:
      connection.close()
```

## monkeypatch

"monkeypatch" is a built-in fixture that lets you safely and temporarily modify code behavior, attributes, dictionaries, or environment variables during a test.

```python
def test_example(monkeypatch):
   car = Car()
   monkeypatch.setattr(car, "calculate_driving_speed", lambda: 10.0) # Overridese the "calculate_driving_speed" function to return 10
   monkeypatch.setenv("DB_PASSWORD", "new password") # Overrides a variable in the .env file
   ...
```

## @pytest.mark.parametrize()

"@pytest.mark.parametrize" runs a test multiple times with different values for the input parameters.

```python
@pytest.mark.parametrize("letter, number", [ ("a", "b"), ("1", "2", "3"), ])
def test_example(letter, number):
   # Use the arguments in your test
   ...
```

## conftest.py

"conftest.py" is a file that contains test configurations, but no tests in itself. It is a hardcoded name that pytest looks for. The file contains fixtures / hooks that are shared between tests.
