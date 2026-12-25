"""Everything the homepage says. Edit this file, then run:  python3 build.py

Text fields accept two bits of markup: **bold** and [link text](https://...).
This file is in a public repository: keep anything that should stay private out of it, comments included.
"""

UPDATED = "2026-12"          # shown in the footer

PERSON = {
    "name": "HuangSheng Gan",
    "affiliation": "UNSW Sydney",
    "url": "https://huangshenggan.com/",
    "email": "ForrestGan1103@outlook.com",
    "github": "https://github.com/forrest-gan2005",
    "scholar": None,         # "https://scholar.google.com/citations?user=..."
    "cv": None,              # "cv.pdf", once the file is in this folder
    "photo": None,           # {"src": "photo.jpg", "alt": "HuangSheng Gan"}: about 400 x 480 px, shown at 160 px
}

# Search results, link previews and structured data.
PAGE_TITLE = "HuangSheng Gan · UNSW Sydney · Language model research"
DESCRIPTION = (
    "HuangSheng Gan is an undergraduate at UNSW Sydney doing independent research on language models: "
    "long-term memory, continual learning and interpretability."
)
TOPICS = [
    "Large language models",
    "Long-term memory in language models",
    "Continual learning",
    "Mechanistic interpretability",
    "Natural language processing",
]

BIO = [
    "I’m a third-year computer science undergraduate at UNSW Sydney, conducting independent research on language models.",
    "My research interests lie in **long-term memory** and **continual learning**. I aim to build language models that "
    "learn from experience, adapt to new information, and retain what matters. I also use **mechanistic "
    "interpretability** to understand how these capabilities emerge and where they break down.",
    "I’m open to research collaborations and internship opportunities.",
]

# The section is left out while this list is empty. Newest first is automatic.
NEWS = [
    # {"date": "2027-03", "text": "Gave a talk on ... at [the reading group](https://...)."},
]

# In the order shown. Preprints and peer-reviewed papers get separate headings automatically.
#   required: title, authors, venue, date ("2026-12" or "2026-12-20"), peer_reviewed, links
#   optional: note ("Oral"), summary (one or two sentences), arxiv (the id), figure
#   figure:   {"svg": "figures/x.svg", "alt": "..."} is inlined, so it follows the colour theme;
#             {"src": "figures/x.png", "alt": "..."} is an ordinary image, shown 200 px wide
PUBLICATIONS = [
    {
        "title": "Recall Is Not Enough: Two Small-Scale Diagnostics of Unprompted Personal-Memory Use in LLMs",
        "authors": ["HuangSheng Gan"],
        "venue": "arXiv preprint",
        "date": "2026-12-20",
        "peer_reviewed": False,
        "arxiv": "2612.33143",
        "links": [
            ("Paper", "https://arxiv.org/abs/2612.33143"),
            ("PDF", "https://arxiv.org/pdf/2612.33143"),
        ],
        "summary": "Models can recall a stored fact about a user when asked, yet often fail to apply it when a later "
                   "request only implies it. Two inexpensive controls separate real memory use from generic advice "
                   "and from the effect of added context.",
        "figure": {
            "svg": "figures/memory.svg",
            "alt": "Diagram: a stored fact reaches a request that asks for it, but not one that only implies it.",
        },
    },
]

# Work in preparation: a descriptive title and one sentence, with no results or venues.
ONGOING = [
    {
        "title": "Effective learning rates and forgetting in fine-tuning",
        "summary": "How pretraining choices such as weight decay change the effective step size of fine-tuning.",
    },
    {
        "title": "Group differences in LLM survey simulations",
        "summary": "Whether language models that answer surveys in place of people preserve differences in how "
                   "groups respond.",
    },
]

# Blog posts. The section is left out while this list is empty; newest first is automatic.
#   The text lives in `source` (Markdown, see README); the page is written to blog/<slug>/index.html.
POSTS = [
    {
        "slug": "never-built",
        "title": "The Programming Language I Never Built",
        "subtitle": "What I learned from trying to design a programming language for language models.",
        "date": "2026-12-25",
        "source": "posts/never-built.md",
    },
]

PROJECTS = [
    {
        "title": "Transformer language model from scratch",
        "summary": "Byte-level BPE tokenizer, Transformer, AdamW and training loop, implemented in PyTorch.",
        "links": [],
    },
    {
        "title": "DeepFM recommendation model",
        "summary": "Click-through-rate model trained in PyTorch on MovieLens-1M, with C++ inference in LibTorch.",
        "links": [("Code", "https://github.com/forrest-gan2005/Deep-Learning-based-Multi-stage-Recommender-System-Retrieval-Ranking-")],
    },
]

EDUCATION = [
    {"place": "UNSW Sydney", "detail": "Bachelor of Computer Science (Artificial Intelligence)", "years": "2024 – present"},
]
