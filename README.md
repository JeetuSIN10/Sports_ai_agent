# 🌐 Sport Report Generator — Sports Intelligence System

An AI-powered intelligence system that generates comprehensive, encyclopedic reports for any sport globally. It leverages real-time web search and advanced LLM reasoning to produce fact-dense, structured data.

---

## 🚀 Features

- **Multi-Topic Search**: Deep-dives into 7 key areas including History, Rules, Equipment, Governing Bodies, Tournaments, Legends, and Economic Impact.
- **Fact-Dense Synthesis**: Powered by **Google Gemini** with a strict "Zero Hallucination" policy.
- **Real-Time Data**: Uses **Tavily Search** to fetch the latest measurements, statistics, and historical milestones.
- **Batch Processing**: Process multiple sports at once using a JSON configuration file.
- **Structured Output**: Generates clean, machine-readable JSON reports based on a strict Pydantic schema.
- **Interactive CLI**: Simple, user-friendly command-line interface for individual report generation.

---

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd all_sports
   ```

2. **Set up a virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Create a `.env` file in the root directory and add your API keys:
   ```env
   GOOGLE_API_KEY=your_gemini_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

---

## 📖 Usage

### 1. Interactive Mode
Run the generator and follow the prompts to enter a sport name:
```bash
python main.py
```

### 2. Batch Mode
Process multiple sports listed in a JSON file:
```bash
python main.py --batch sports_list.json
```
*Example `sports_list.json`:*
```json
[
  {"sport": "Basketball"},
  {"sport": "Tennis"},
  {"sport": "Formula 1"}
]
```

### 3. Agent CLI
You can also run the agent directly for specific sports:
```bash
python agent.py "Cricket"
```

---

## 🏗️ Project Structure

- `main.py`: Entry point for the CLI and batch processing logic.
- `agent.py`: Core AI logic utilizing LangChain, Gemini, and Tavily.
- `schema.py`: Pydantic models defining the structured report format.
- `requirements.txt`: Project dependencies.
- `*_report.json`: Automatically generated sport reports.

---

## 🛡️ Technical Stack

- **LLM**: Google Gemini (`gemini-flash-latest`)
- **Orchestration**: LangChain
- **Search**: Tavily Search API
- **Validation**: Pydantic
- **Environment**: Python 3.10+

---

## 📝 License
This project is for educational and research purposes. All data generated is sourced from public web results via Tavily.
