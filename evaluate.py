"""Measure FAQ retrieval and no-match routing on fictional sample tickets."""

from helpdesk import find_articles, load_faq

ANSWERABLE = [
    ("I have not seen a scan on my tracking link yet.", "track-order"),
    ("Does standard shipping include weekends?", "shipping-time"),
    ("The zip code in my shipping address has a typo.", "change-address"),
    ("Is there a way to cancel my order before it is packed?", "cancel-order"),
    ("I haven't opened the item. Can I send it back?", "return-item"),
    ("My refund still hasn't reached my card.", "refund-status"),
    ("I need proof of purchase for an expense claim.", "download-invoice"),
    ("The reset link for my password expired.", "reset-password"),
    ("I signed up with my old inbox. How can I update my email?", "change-email"),
    ("Can I enter another coupon at checkout?", "apply-discount"),
    ("Can I pay with a debit card?", "payment-methods"),
    ("My sketchbook arrived broken and bent.", "damaged-item"),
    ("The second pen is missing from the box.", "missing-item"),
    ("Can you deliver abroad to Spain?", "international-shipping"),
    ("Will the dotted notebook come back in stock?", "restock-alert"),
]

UNANSWERABLE = [
    "Could you emboss my initials on the notebook?",
    "Do you offer wholesale pricing for schools?",
    "Can I apply for an internship at Papertrail?",
    "Is the paper made from recycled materials?",
    "Can you include a handwritten gift note?",
]


def main():
    articles = load_faq()
    top_one = top_three = needs_review = 0
    for ticket, expected_id in ANSWERABLE:
        found = [article.id for article in find_articles(ticket, articles)]
        top_one += found[:1] == [expected_id]
        top_three += expected_id in found
        if found[:1] != [expected_id]:
            print(f"Retrieval miss [{expected_id}] {ticket} -> {found}")
    for ticket in UNANSWERABLE:
        found = find_articles(ticket, articles)
        if found:
            print(f"Should route to review: {ticket} -> {[article.id for article in found]}")
        else:
            needs_review += 1

    print(f"Correct FAQ ranked first: {top_one}/{len(ANSWERABLE)}")
    print(f"Correct FAQ in top three: {top_three}/{len(ANSWERABLE)}")
    print(f"Unanswerable tickets routed to review: {needs_review}/{len(UNANSWERABLE)}")


if __name__ == "__main__":
    main()
