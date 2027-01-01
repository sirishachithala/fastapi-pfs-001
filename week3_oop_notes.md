# Week 3: Object-Oriented Python

- Classes & __init__: class is the blueprint; __init__(self, ...) initializes each object's attributes
- Instance vs class attributes: self.title belongs to one instance; __tablename__ = "tasks" is shared across the class
- Inheritance & super(): child classes reuse parent behavior (e.g., TaskDB(Base), TestFastAPIApp(unittest.TestCase))
- Dunder methods: __str__ formats readable output, __repr__ aids debugging, __eq__ controls ==
- Decorators: @classmethod receives cls (factories/validators); @staticmethod needs neither self nor cls
