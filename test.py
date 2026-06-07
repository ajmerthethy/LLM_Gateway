
from llm_gateway import generate 

messages = [
    {"role": "system", "content": "You write in all caps."},
    {"role": "user", "content": "Explain waht an API is in one sentence."},

]

print(generate(provider="openai", model="gpt-4o-mini", messages = messages))
print(generate(provider="anthropic", model="clause-haiku-4-5", messages=messages))
