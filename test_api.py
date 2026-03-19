import requests

# Test student login
print("Testing student login...")
try:
    response = requests.post('http://localhost:5000/students/login', 
        json={'Email': 'john.smith@email.com', 'Password': 'password123'},
        timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test instructor login
print("\nTesting instructor login...")
try:
    response = requests.post('http://localhost:5000/instructors/login',
        json={'Email': 'robert.anderson@university.edu', 'Password': 'password123'},
        timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
