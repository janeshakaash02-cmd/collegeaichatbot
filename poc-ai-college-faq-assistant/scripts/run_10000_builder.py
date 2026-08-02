from scripts.generate_10000_faqs import build_10000_faqs

if __name__ == "__main__":
    print("Building 10,000+ FAQ database...")
    build_10000_faqs()
    print("Done populating data/college_faq.md!")
