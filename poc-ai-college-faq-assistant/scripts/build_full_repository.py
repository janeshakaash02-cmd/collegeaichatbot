"""Script to build complete 1500+ FAQ database into data/college_faq.md."""

from pathlib import Path
from scripts.generate_1200_faqs import build_1200_faqs

if __name__ == "__main__":
    print("Building complete 1,500+ FAQ database...")
    build_1200_faqs()
    print("Done populating data/college_faq.md!")
