# 🎯 CompeteTrack AI — Product Intelligence Analyzer

A competitive intelligence web application that tracks e-commerce products, monitors price changes, detects feature updates, and generates AI-powered business insights.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-blue?logo=sqlite&logoColor=white)

---

## ✨ Features

| Feature | Description |
|---|---|
| **Product Scraping** | Extract name, brand, price, description, features, and images from any product URL |
| **Price Tracking** | Historical price monitoring with interactive trend charts |
| **Change Detection** | Automatic comparison of price movements, feature additions/removals, and description rewrites |
| **AI Insights** | GPT-4o or Gemini-powered competitive analysis and business recommendations |
| **Dashboard** | Premium dark-themed UI with glassmorphism cards, animated gradients, and Plotly charts |
| **Multi-Product** | Track and compare unlimited competitor products side-by-side |
| **Snapshot Timeline** | Full audit trail of every scrape with diff views |

---

## 🚀 Quick Start

### 1. Clone / Navigate to Project

```bash
cd competetrack-ai
```

### 2. Create Virtual Environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

```bash
copy .env.example .env
```

Edit `.env` and add your API keys:

```env
# At minimum, one LLM key for AI insights:
GEMINI_API_KEY=your_gemini_key_here
LLM_PROVIDER=gemini

# Optional: Better scraping via Firecrawl
FIRECRAWL_API_KEY=your_firecrawl_key_here
```

| API | What it does | Get a key |
|---|---|---|
| **Gemini** | AI competitive insights | [Google AI Studio](https://aistudio.google.com/apikey) |
| **OpenAI** | Alternative LLM backend | [OpenAI Platform](https://platform.openai.com/api-keys) |
| **Firecrawl** | Premium web scraping | [firecrawl.dev](https://firecrawl.dev) |

> **Note:** The app works without any API keys — scraping uses BeautifulSoup as a fallback, and AI insights will show a setup prompt.

### 5. Run the App

```bash
streamlit run app.py
```

The app will open at **http://localhost:8501**.

---

## 📁 Project Structure

```
competetrack-ai/
├── app.py              # Streamlit dashboard (main entry point)
├── scraper.py          # Product scraper (Firecrawl + BeautifulSoup)
├── db.py               # SQLite database layer
├── compare.py          # Snapshot comparison engine
├── ai_insights.py      # LLM-powered insight generator
├── utils.py            # Shared utilities
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── .env                # Your API keys (not committed)
├── .streamlit/
│   └── config.toml     # Streamlit theme configuration
└── competetrack.db     # SQLite database (auto-created)
```

---

## 🛠 How It Works

### Scraping Pipeline
1. User submits a product URL
2. System tries **Firecrawl API** first (if key configured)
3. Falls back to **BeautifulSoup** with multi-strategy extraction:
   - JSON-LD structured data (schema.org/Product)
   - Open Graph meta tags
   - Common CSS selectors (Amazon, Shopify, WooCommerce patterns)
   - `<title>` and `<meta description>` fallback

### Change Detection
When a product is rescraped, the system compares the new snapshot with the previous one:
- **Price**: Detects increases, decreases, and calculates percentage change
- **Features**: Identifies added and removed features via set comparison
- **Description**: Computes similarity ratio and generates unified diffs

### AI Insights
The LLM receives full product context (info, changes, price history) and generates:
- Price strategy assessment
- Product positioning analysis
- Competitive implications
- Executive summary

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `gemini` | LLM backend: `openai` or `gemini` |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `GEMINI_API_KEY` | — | Google Gemini API key |
| `FIRECRAWL_API_KEY` | — | Firecrawl API key for premium scraping |

### Streamlit Theme

Edit `.streamlit/config.toml` to customise colors and fonts.

---

## 📝 License

This project is provided as-is for educational and personal use.
