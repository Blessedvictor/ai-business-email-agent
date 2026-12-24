from app.agent.memory import BusinessMemory


memory = BusinessMemory("data/test_memory.db")

# Store business knowledge
memory.remember(
    key="customer_001",
    value="Customer prefers email communication.",
    metadata={
        "customer": "Customer 001",
        "source": "email"
    }
)

# Retrieve knowledge
result = memory.recall("customer_001")

print("RECALLED BUSINESS MEMORY:")
print(result)

# Search stored knowledge
print("\nSEARCH RESULTS:")
print(memory.search("customer"))
