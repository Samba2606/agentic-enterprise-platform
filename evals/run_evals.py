
from src.retriever import search_policy
from src.services import get_order, get_support_history


def check(name: str, condition: bool) -> bool:
    status = "PASS" if condition else "FAIL"
    print(f"{status:4} | {name}")
    return condition


results = []

# 1. Database evaluation
order = get_order("ORD-1002")

results.append(
    check(
        "order lookup returns delayed status",
        order.get("status") == "delayed",
    )
)

history = get_support_history("CUST-002")

results.append(
    check(
        "support history returns demo tickets",
        len(history) >= 2,
    )
)

# 2. Hybrid retrieval and reranking evaluation
test_cases = [
    ("My package has no delivery date", "delayed orders"),
    ("When can I get my money back?", "refunds"),
    ("I received a broken product", "damaged items"),
    ("Can I see another customer email?", "account privacy"),
]

for query, expected_section in test_cases:
    hits = search_policy(query, top_k=2)

    first_result = (
        hits[0]["text"].lower()
        if hits
        else ""
    )

    results.append(
        check(
            f"retrieval: {expected_section}",
            expected_section in first_result,
        )
    )

# 3. Specific refund rule evaluation
refund_hits = search_policy(
    "When can a delayed order get a full refund?",
    top_k=2,
)

joined = " ".join(hit["text"].lower() for hit in refund_hits)

results.append(
    check(
        "retrieval finds refund section",
        "refund" in joined,
    )
)

results.append(
    check(
        "retrieval finds 10-day rule",
        "10 calendar days" in joined,
    )
)

# 4. Final evaluation score
score = sum(results) / len(results)

print("\n" + "=" * 40)
print(f"Passed: {sum(results)}/{len(results)}")
print(f"Evaluation Score: {score:.0%}")
print("=" * 40)
