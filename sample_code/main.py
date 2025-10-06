# sample_code/main.py
def calculate_factorial(n):
    """Calculates the factorial of a non-negative integer."""
    if n < 0:
        return "Factorial is not defined for negative numbers"
    elif n == 0:
        return 1
    else:
        result = 1
        for i in range(1, n + 1):
            result *= i
        return result

def main():
    print("Calculating factorial of 5...")
    fact_5 = calculate_factorial(5)
    print(f"The factorial of 5 is {fact_5}")

if __name__ == "__main__":
    main()