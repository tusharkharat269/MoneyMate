import re
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional,Any
from app.utils.logger import setupLogger
import json
from langchain_openai import ChatOpenAI
from app.config.settings import LLMConfiguration

logger = setupLogger(__name__)

# Traditional csv transaction retriver
class CSVTransactionRetriever:
    def __init__(self, csv_file_path: Optional[str] = None, df: Optional[pd.DataFrame] = None):
        if df is not None:
            self.df = df.copy()
        elif csv_file_path:
            self.df = pd.read_csv(csv_file_path)
        else:
            raise ValueError("Provide either csv_file_path or df")

        # Normalize column names
        col_map = {
            "date": "Date", "time": "Time", "description": "Description",
            "type": "Type", "amount": "Amount", "transaction_id": "Transaction_ID",
            "paid_by": "Paid_By", "paid_to": "Paid_To", "category": "Category"
        }
        self.df.columns = [col_map.get(c.lower(), c) for c in self.df.columns]

        if "Date" in self.df.columns:
            self.df["Date"] = pd.to_datetime(self.df["Date"], errors="coerce")

        # Precompute lowercase versions for matching
        self._categories = self.df["Category"].dropna().unique().tolist() if "Category" in self.df.columns else []
        self._paid_by_values = self.df["Paid_By"].dropna().unique().tolist() if "Paid_By" in self.df.columns else []
        self._paid_to_values = self.df["Paid_To"].dropna().unique().tolist() if "Paid_To" in self.df.columns else []

    # DATE PARSING
    def _resolve_date_range(self, query: str) -> Optional[tuple]:
        """Extract date range from query using pure rules. Returns (start, end) or None."""
        q = query.lower()
        today = pd.Timestamp(datetime.now().date())

        if "today" in q:
            return (today, today)
        if "yesterday" in q:
            y = today - timedelta(days=1)
            return (y, y)
        if "last week" in q:
            # last 7 days
            return (today - timedelta(days=7), today - timedelta(days=1))
        if "this week" in q:
            monday = today - timedelta(days=today.weekday())
            return (monday, today)
        if "last month" in q:
            first_of_this = today.replace(day=1)
            last_of_prev = first_of_this - timedelta(days=1)
            first_of_prev = last_of_prev.replace(day=1)
            return (first_of_prev, last_of_prev)
        if "this month" in q:
            return (today.replace(day=1), today)
        if "last 7 days" in q or "past 7 days" in q:
            return (today - timedelta(days=7), today)
        if "last 30 days" in q or "past 30 days" in q:
            return (today - timedelta(days=30), today)

        # Explicit date: "in january 2025", "january 2025"
        month_match = re.search(
            r"(january|february|march|april|may|june|july|august|september|october|november|december)\s*(\d{4})?",
            q
        )
        if month_match:
            month_name = month_match.group(1)
            year = int(month_match.group(2)) if month_match.group(2) else today.year
            month_num = pd.Timestamp(f"{month_name} 1 {year}").month
            start = pd.Timestamp(year, month_num, 1)
            # end of that month
            if month_num == 12:
                end = pd.Timestamp(year + 1, 1, 1) - timedelta(days=1)
            else:
                end = pd.Timestamp(year, month_num + 1, 1) - timedelta(days=1)
            return (start, end)

        # Explicit date range: "from 2025-01-01 to 2025-01-31"
        range_match = re.search(
            r"from\s+(\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})", q
        )
        if range_match:
            return (pd.Timestamp(range_match.group(1)), pd.Timestamp(range_match.group(2)))

        return None  # no date filter

    # AMOUNT PARSING
    def _resolve_amount_filter(self, query: str) -> Optional[dict]:
        """
        Parses amount conditions from query.
        Returns dict with keys: 'mode' and relevant values.
        Modes: 'top_n', 'bottom_n', 'above', 'below', 'between', 'exact'
        """
        q = query.lower()

        # "top 3 / highest 3 / 3 highest / largest 3 transactions"
        top_match = re.search(r"(?:top|highest|largest|biggest)\s+(\d+)", q) or \
                    re.search(r"(\d+)\s+(?:highest|largest|biggest|top)", q)
        if top_match:
            return {"mode": "top_n", "n": int(top_match.group(1))}

        # "lowest 3 / smallest 3 / bottom 3"
        bot_match = re.search(r"(?:bottom|lowest|smallest)\s+(\d+)", q) or \
                    re.search(r"(\d+)\s+(?:lowest|smallest|bottom)", q)
        if bot_match:
            return {"mode": "bottom_n", "n": int(bot_match.group(1))}

        # "more than 500 / above 500 / greater than 500 / over 500"
        above_match = re.search(r"(?:more than|above|greater than|over|exceeding)\s*(\d+(?:\.\d+)?)", q)
        if above_match:
            return {"mode": "above", "value": float(above_match.group(1))}

        # "less than 500 / below 500 / under 500"
        below_match = re.search(r"(?:less than|below|under)\s*(\d+(?:\.\d+)?)", q)
        if below_match:
            return {"mode": "below", "value": float(below_match.group(1))}

        # "between 100 and 500"
        between_match = re.search(r"between\s*(\d+(?:\.\d+)?)\s*(?:and|to|-)\s*(\d+(?:\.\d+)?)", q)
        if between_match:
            return {"mode": "between", "min": float(between_match.group(1)), "max": float(between_match.group(2))}

        return None  # no amount filter

    # CATEGORY PARSING
    def _resolve_categories(self, query: str) -> Optional[List[str]]:
        """Match query words against actual categories in the data (case-insensitive)."""
        q = query.lower()
        matched = [cat for cat in self._categories if cat.lower() in q]
        return matched if matched else None

    # TYPE PARSING  (CREDIT / DEBIT)
    def _resolve_type(self, query: str) -> Optional[List[str]]:
        q = query.lower()
        types = []
        if re.search(r"\bcredit\b", q):
            types.append("CREDIT")
        if re.search(r"\bdebit\b", q):
            types.append("DEBIT")
        # synonyms
        if re.search(r"\b(spent|spending|expense|paid|payment out)\b", q):
            types.append("DEBIT")
        if re.search(r"\b(received|income|earning|refund)\b", q):
            types.append("CREDIT")
        return list(set(types)) if types else None

    # PAID_BY / PAID_TO PARSING
    def _resolve_person(self, query: str, column_values: List[str], trigger_words: List[str]) -> Optional[List[str]]:
        """Generic person matcher: checks if any known name from the data appears in the query."""
        q = query.lower()
        # Only activate if query has a trigger phrase like "paid by", "from", "to", etc.
        if not any(tw in q for tw in trigger_words):
            return None
        matched = [name for name in column_values if name.lower() in q]
        return matched if matched else None

    # KEYWORD / DESCRIPTION PARSING
    def _resolve_keywords(self, query: str) -> Optional[List[str]]:
        """
        Extract description keywords. These are words in the query that are NOT
        structural filter words — they are actual transaction description terms.
        We match against what actually exists in the Description column.
        """
        if "Description" not in self.df.columns:
            return None

        # Get all unique words that appear in descriptions
        desc_words = set()
        for desc in self.df["Description"].dropna().astype(str):
            desc_words.update(w.lower() for w in re.findall(r"\w+", desc))

        # Words from query
        query_words = set(w.lower() for w in re.findall(r"\w+", query))

        # Stopwords / structural words to ignore
        stopwords = {
            "what", "are", "my", "the", "show", "me", "find", "get", "list",
            "all", "transactions", "transaction", "how", "much", "many", "is",
            "it", "of", "in", "for", "on", "at", "to", "from", "and", "or",
            "a", "an", "i", "do", "did", "have", "has", "been", "this",
            "that", "with", "by", "highest", "lowest", "top", "bottom",
            "last", "week", "month", "today", "yesterday", "credit", "debit",
            "spent", "spending", "amount", "more", "than", "less", "above",
            "below", "between", "over", "under", "greater", "biggest", "largest",
            "smallest", "total", "sum", "recent", "latest", "newest",
        }

        # Intersection: words that are both in the query AND in actual descriptions
        matched = query_words & desc_words - stopwords
        return list(matched) if matched else None

    # MAIN RETRIEVAL
    def retrieve_transactions(self, query: str, limit: int = 50) -> List[Dict]:
        """
        Main entry point. Parses query with deterministic rules,
        then filters the DataFrame directly. No LLM involved.
        """
        logger.info("Query: %s", query)
        df = self.df.copy()

        # 1. Date filter
        date_range = self._resolve_date_range(query)
        if date_range and "Date" in df.columns:
            start, end = date_range
            df = df[(df["Date"] >= start) & (df["Date"] <= end)]
            logger.info("Date filter applied: %s to %s → %d rows", start.date(), end.date(), len(df))

        # 2. Category filter
        categories = self._resolve_categories(query)
        if categories and "Category" in df.columns:
            df = df[df["Category"].str.upper().isin([c.upper() for c in categories])]
            logger.info("Category filter: %s → %d rows", categories, len(df))

        # 3. Type filter (CREDIT/DEBIT)
        types = self._resolve_type(query)
        if types and "Type" in df.columns:
            df = df[df["Type"].str.upper().isin(types)]
            logger.info("Type filter: %s → %d rows", types, len(df))

        # 4. Paid_By / Paid_To filter
        paid_by = self._resolve_person(query, self._paid_by_values, ["paid by", "from", "by"])
        if paid_by and "Paid_By" in df.columns:
            pattern = "|".join(re.escape(p) for p in paid_by)
            df = df[df["Paid_By"].astype(str).str.contains(pattern, case=False, na=False)]
            logger.info("Paid_By filter: %s → %d rows", paid_by, len(df))

        paid_to = self._resolve_person(query, self._paid_to_values, ["paid to", "to", "sent to"])
        if paid_to and "Paid_To" in df.columns:
            pattern = "|".join(re.escape(p) for p in paid_to)
            df = df[df["Paid_To"].astype(str).str.contains(pattern, case=False, na=False)]
            logger.info("Paid_To filter: %s → %d rows", paid_to, len(df))

        # 5. Description keyword filter
        keywords = self._resolve_keywords(query)
        if keywords and "Description" in df.columns:
            pattern = "|".join(re.escape(k) for k in keywords)
            df = df[df["Description"].astype(str).str.contains(pattern, case=False, na=False)]
            logger.info("Keyword filter: %s → %d rows", keywords, len(df))

        # 6. Amount filter (includes top_n / bottom_n sorting)
        amount_filter = self._resolve_amount_filter(query)
        if amount_filter and "Amount" in df.columns:
            mode = amount_filter["mode"]

            if mode == "top_n":
                df = df.nlargest(amount_filter["n"], "Amount")
            elif mode == "bottom_n":
                df = df.nsmallest(amount_filter["n"], "Amount")
            elif mode == "above":
                df = df[df["Amount"] > amount_filter["value"]]
            elif mode == "below":
                df = df[df["Amount"] < amount_filter["value"]]
            elif mode == "between":
                df = df[(df["Amount"] >= amount_filter["min"]) & (df["Amount"] <= amount_filter["max"])]

            logger.info("Amount filter (%s) applied → %d rows", mode, len(df))
        else:
            # Default: cap at limit
            df = df.head(limit)

        logger.info("Final result: %d rows", len(df))
        return df.to_dict("records")





# LLM base csv transaction retriver
def _parse_llm_json(content: str) -> Dict[str, Any]:
    """Safely parse JSON from LLM response (may be wrapped in markdown)."""
    text = (content or "").strip()
    # Remove markdown code block if present
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()
    return json.loads(text)

class CSVTransactionRetrieverLLM:
    def __init__(self, csv_file_path: Optional[str] = None, df: Optional[pd.DataFrame] = None):
        if df is not None:
            self.df = df.copy()
        elif csv_file_path:
            self.df = pd.read_csv(csv_file_path)
        else:
            raise ValueError("Provide either csv_file_path or df")
        if "Date" in self.df.columns:
            self.df["Date"] = pd.to_datetime(self.df["Date"], errors="coerce")
        # Normalize column names to match expected (Date, Time, Description, Type, Amount, etc.)
        col_map = {"date": "Date", "time": "Time", "description": "Description", "type": "Type",
                   "amount": "Amount", "transaction_id": "Transaction_ID", "paid_by": "Paid_By",
                   "paid_to": "Paid_To", "category": "Category"}
        for old, new in col_map.items():
            if old in self.df.columns and new not in self.df.columns:
                self.df = self.df.rename(columns={old: new})
        
        llm_config = LLMConfiguration()

        self.BASE_URL = llm_config.BASE_URL
        self.API_KEY = llm_config.API_KEY

        self.llm = ChatOpenAI(
            model= llm_config.LLM_MODEL,
            temperature= llm_config.TEMPERATURE,
            api_key=self.API_KEY,
            base_url=self.BASE_URL,
        )
        
    def parse_nlp_query(self, query: str) -> Dict[str, Any]:
        """Convert natural language query to structured filters using OpenAI"""
        prompt = f"""
        Convert this natural language query about transactions into structured filters.
        Available columns: Date, Time, Description, Type(CREDIT/DEBIT), Amount, Transaction_ID, 
        Paid_By, Paid_To, Category(Food/Grocery/Utilities/Travel/Shopping/Entertainment/P2P)
        
        Query: "{query}"
        
        Return ONLY JSON in this exact format:
        {{
            "date_range": {{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}},
            "categories": ["list", "of", "categories"],
            "types": ["CREDIT", "DEBIT"],
            "keywords": ["description", "keywords"],
            "amount_range": {{"min": 0, "max": 1000}},
            "paid_by": ["names"],
            "paid_to": ["names"]
        }}
        
        If no specific filter mentioned, use empty list/null values.
        For dates, recognize: today, yesterday, last week, this month, etc.
        """
        
        response = self.llm.invoke(prompt)
        logger.info("LLM filters response: %s", getattr(response, "content", response))
        return _parse_llm_json(response.content if hasattr(response, "content") else str(response))
    
    def apply_filters(self, filters: Dict[str, Any]) -> pd.DataFrame:
        """Apply structured filters to dataframe"""
        filtered_df = self.df.copy()
        
        # Date range filter
        if filters.get('date_range') and 'Date' in filtered_df.columns:
            dr = filters['date_range']
            if dr.get('start') and dr.get('end'):
                start_date = pd.to_datetime(dr['start'], errors='coerce')
                end_date = pd.to_datetime(dr['end'], errors='coerce')
                if pd.notna(start_date) and pd.notna(end_date):
                    filtered_df = filtered_df[
                        (filtered_df['Date'] >= start_date) & (filtered_df['Date'] <= end_date)
                    ]
        
        # Category filter
        if filters.get('categories') and 'Category' in filtered_df.columns:
            filtered_df = filtered_df[
                filtered_df['Category'].isin(filters['categories'])
            ]
        # Type filter
        if filters.get('types') and 'Type' in filtered_df.columns:
            filtered_df = filtered_df[
                filtered_df['Type'].isin(filters['types'])
            ]
        # Keywords in description
        if filters.get('keywords') and 'Description' in filtered_df.columns:
            keyword_pattern = '|'.join(re.escape(k) for k in filters['keywords'])
            filtered_df = filtered_df[
                filtered_df['Description'].astype(str).str.contains(keyword_pattern, case=False, na=False)
            ]
        # Amount range
        if filters.get('amount_range') and 'Amount' in filtered_df.columns:
            min_amt = filters['amount_range'].get('min') or 0
            max_amt = filters['amount_range'].get('max') or float('inf')
            filtered_df = filtered_df[
                (filtered_df['Amount'] >= min_amt) & (filtered_df['Amount'] <= max_amt)
            ]
        # Paid by/to
        if filters.get('paid_by') and 'Paid_By' in filtered_df.columns:
            paid_by_pattern = '|'.join(re.escape(p) for p in filters['paid_by'])
            filtered_df = filtered_df[
                filtered_df['Paid_By'].astype(str).str.contains(paid_by_pattern, case=False, na=False)
            ]
        if filters.get('paid_to') and 'Paid_To' in filtered_df.columns:
            paid_to_pattern = '|'.join(re.escape(p) for p in filters['paid_to'])
            filtered_df = filtered_df[
                filtered_df['Paid_To'].astype(str).str.contains(paid_to_pattern, case=False, na=False)
            ]
        return filtered_df
    
    def retrieve_transactions(self, query: str, limit: int = 50) -> List[Dict]:
        """Main method: NLP query -> structured filters -> relevant rows"""
        filters = self.parse_nlp_query(query)
        results = self.apply_filters(filters)
        
        # Return relevant rows as list of dicts
        return results.head(limit).to_dict('records')