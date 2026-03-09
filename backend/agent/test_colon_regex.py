def test_function():
    # Test dictionary literals
    config = {"key": "value", "number": 42}
    nested = {"outer": {"inner": "test"}}
    
    # Test control structures that should get colons
    if True:
        print("if block")
    elif False:
        print("elif block") 
    else:
        print("else block")
    
    # Test loops
    for i in range(3):
        print(f"loop {i}")
    
    while True:
        break
    
    # Test function definition
    def inner_func():
        return {"result": True}
    
    return config