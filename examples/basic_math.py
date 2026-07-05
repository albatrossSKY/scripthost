from typing import Literal

def add_numbers(a: int, b: int = 10) -> int:
    """
    Adds two integers together.
    
    Args:
        a: The first number.
        b: The second number (defaults to 10).
    """
    print(f"Adding numbers: {a} and {b}")
    return a + b

def calculate_power(base: float, exponent: float = 2.0) -> float:
    """
    Raises a base number to an exponent.
    
    Args:
        base: The base number.
        exponent: The exponent value (defaults to 2.0).
    """
    print(f"Calculating power: {base} ^ {exponent}")
    return base ** exponent

def generate_sentence(name: str, age: int, is_developer: bool = True, accent: Literal["casual", "formal"] = "casual") -> str:
    """
    Generates a personalized sentence using name, age, and professional info.
    
    Args:
        name: Name of the person.
        age: Age in years.
        is_developer: Whether this person writes code.
        accent: Tone of the generated sentence.
    """
    print(f"Generating greeting sentence for name={name}, is_developer={is_developer}")
    dev_str = "is a software engineer" if is_developer else "enjoys computing"
    
    if accent == "formal":
        return f"Greetings. We present {name}, who is {age} years of age, and {dev_str}."
    else:
        return f"Hey, this is {name}! They are {age} years old and {dev_str}."
