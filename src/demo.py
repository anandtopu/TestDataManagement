from faker import Faker

fake = Faker()

# Example of masking a name
masked_name = fake.name()
print(masked_name)

# Example of masking an address
masked_address = fake.address()
print(masked_address)