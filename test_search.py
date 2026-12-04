from personalized_learning.search_tool import search_learning_resources

result = search_learning_resources("Docker")

print("\n" + "=" * 60)
print(f" LEARNING RESOURCES FOR: {result['skill'].upper()}")
print(f" TOTAL RESULTS: {result['total_results']}")
print("=" * 60)

for index, resource in enumerate(result["resources"], start=1):

    print(f"\nResource {index}")
    print("-" * 40)

    print(f"Title       : {resource['title']}")
    print(f"URL         : {resource['url']}")
    print(f"Relevance   : {resource['score']:.2f}")
    print(f"Description : {resource['content'][:200]}...")

print("\n" + "=" * 60)