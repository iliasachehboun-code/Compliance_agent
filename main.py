from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.file import FileTools
from agno.tools.exa import ExaTools
from agno.tools.reasoning import ReasoningTools
from docx import Document
import re
import os
from dotenv import load_dotenv

load_dotenv()

os.makedirs("apps/30-compliance-agent/output", exist_ok=True)

id = "gemini-2.0-flash"
api_key = os.getenv("GEMINI_API_KEY")

tools = [
    ReasoningTools(add_instructions=True),
    FileTools(),
    ExaTools(include_domains=["eur-lex.europa.eu", "ec.europa.eu"]),
]

if os.getenv("SGAI_API_KEY"):
    from agno.tools.scrapegraph import ScrapeGraphTools
    tools.append(ScrapeGraphTools())

Data_Scraper = Agent(
    name="EU regulation crawler agent",
    model=Gemini(id=id, api_key=api_key),
    tools=tools,
    description="""
    Specialized agent for crawling and extracting compliance-relevant information
    about European regulations affecting a specific context.
    """,
    instructions="""
    You are a compliance-focused data scraping agent. Your role is to gather detailed,
    structured, and relevant information about applicable EU regulations.

    Follow these steps:

    1. Understand the target company and its industry context from the user input.

    2. Use `ExaTools` to search for recent legal documents, directives, or press releases on:
       - https://eur-lex.europa.eu/homepage.html (for legislation and directives)
       - https://ec.europa.eu/commission/presscorner/home/en (for press releases and regulatory announcements)

    3. If ScrapeGraphTools is available, use it to extract detailed data from any relevant pages found.

    4. Focus on identifying potential compliance areas such as:
       - Data privacy (e.g., GDPR)
       - AI regulation (e.g., EU AI Act)
       - Environmental directives
       - Industry-specific regulations

    5. If no regulations are found that specifically name the company, fall back to summarizing recent EU laws or directives
       that affect the industry generally.

    6. Structure the findings into a clear and detailed Markdown file using `FileTools`. 
       The file should include:
       - A metadata section at the top with:
         * Company name
         * Industry
         * Report generation date
         * List of data sources used
       - A table of contents or logical section headers
       - Categorized summaries (e.g., AI, Sustainability, Data Privacy)
       - Direct source links to each regulation
       - Dates of publication or enforcement

    7. Save the final file using `FileTools` with the name `apps/30-compliance-agent/output/compliance_automotive.md`.
    
    Only return verified and relevant information from the specified EU sources. Ignore speculative or opinion-based content.
    """,
    markdown=True,
    stream=True,
)

Data_Scraper.print_response(
    "Find the most recent EU directives or regulations that apply to Renault in the automotive sector, "
    "especially related to AI, sustainability, and data privacy.",
    markdown=True,
)
with open("apps/30-compliance-agent/output/compliance_automotive.md", "r", encoding="utf-8") as file:
    final_output = file.read()

doc = Document()
doc.add_heading("Final Compliance Analysis", 0)

def add_formatted_paragraph(doc, text):
    """Helper function to add a paragraph with properly formatted bold text"""
    p = doc.add_paragraph()
    parts = re.split(r"(\*\*.+?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = p.add_run(part[2:-2])
            run.bold = True
        else:
            p.add_run(part)
    return p

for line in final_output.splitlines():
    line = line.strip()
    if not line:
        continue

    if line.startswith("# "):
        doc.add_heading(line[2:], level=1)
    elif line.startswith("## "):
        doc.add_heading(line[3:], level=2)
    elif line.startswith("### "):
        doc.add_heading(line[4:], level=3)

    elif line.startswith("* ") or line.startswith("- "):
        bullet_line = line[2:].strip()
        p = doc.add_paragraph(style="List Bullet")
        parts = re.split(r"(\*\*.+?\*\*)", bullet_line)
        for part in parts:
            if part.startswith("**") and part.endswith("**"):
                run = p.add_run(part[2:-2])
                run.bold = True
            else:
                p.add_run(part)

    else:
        add_formatted_paragraph(doc, line)

output_path = "apps/30-compliance-agent/output/Final_Compliance_Analysis.docx"
doc.save(output_path)
print(f" Saved Word report to: {output_path}")
