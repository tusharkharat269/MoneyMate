# Install required packages (run once)
# !pip install pandas scikit-learn numpy nltk

import pandas as pd
import numpy as np
import re
from typing import Tuple, Optional, Dict, List
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

# For text preprocessing
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import WordNetLemmatizer
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords', quiet=True)
    try:
        nltk.data.find('corpora/wordnet')
    except LookupError:
        nltk.download('wordnet', quiet=True)
except ImportError:
    print("Note: nltk not available, using basic preprocessing")

# For ML models
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
from sklearn.calibration import CalibratedClassifierCV

 # Define categories
CATEGORIES = [
    "Food", "Grocery", "Utilities",
    "Travel", "Shopping", "Entertainment", "P2P"
]

class TransactionCategorizer:

    def __init__(self):
        # Initialize lemmatizer and stopwords (if available)
        try:
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(stopwords.words('english'))
        except:
            self.lemmatizer = None
            self.stop_words = set()

    def clean_text(self,text: str, advanced: bool = True) -> str:
        """Enhanced text normalization"""
        if pd.isna(text):
            return ""
        
        text = str(text).lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        if advanced and self.lemmatizer:
            try:
                # Tokenize and lemmatize
                tokens = word_tokenize(text)
                # Remove stopwords and lemmatize
                tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                        if token not in self.stop_words and len(token) > 2]
                text = ' '.join(tokens)
            except:
                pass
        
        return text

    def build_text(self,row: pd.Series) -> str:
        """Build combined text from transaction fields"""
        desc = self.clean_text(row.get('Description', ''), advanced=False)
        paid_to = self.clean_text(row.get('Paid_To', ''), advanced=False)
        trans_type = self.clean_text(row.get('Type', ''), advanced=False)
        
        combined = f"{desc} {paid_to} {trans_type}"
        return self.clean_text(combined, advanced=True)

    def rule_based_category(self,row: pd.Series) -> Optional[str]:
        """Enhanced rule-based categorization with comprehensive patterns"""
        text = self.build_text(row)
        
        if not text:
            return None
        
        # P2P detection - patterns for person-to-person transfers
        # Check for long numeric strings (UPI IDs, phone numbers)
        if re.search(r'\b\d{8,}\b', text):
            return "P2P"
        
        # Check if it's a person name pattern (all caps, multiple words)
        paid_to = str(row.get('Paid_To', '')).strip()
        if paid_to and not pd.isna(paid_to):
            # If Paid_To looks like a person name (not a business)
            if re.match(r'^[A-Z\s]+$', paid_to) and len(paid_to.split()) >= 2:
                # Exclude known business patterns
                business_indicators = ['service', 'market', 'store', 'shop', 'hotel', 
                                    'restaurant', 'ltd', 'limited', 'pvt', 'private']
                if not any(ind in paid_to.lower() for ind in business_indicators):
                    return "P2P"
        
        # Comprehensive keyword rules with priority
        rules = {
            "Food": [
                "swiggy", "zomato", "restaurant", "food", "cafe", "hotel", 
                "dining", "pizza", "burger", "food service", "tiffin", "lunch", 
                "dinner", "breakfast", "meal", "biryani", "thali","veg"
            ],
            "Grocery": [
                "grocery", "super market", "supermarket", "milk", "vegetable", 
                "bigbasket", "grofers", "dmart", "reliance", "more", "spencer",
                "food service", "kirana", "provision", "store","blinkit"
            ],
            "Utilities": [
                "electricity", "recharge", "water", "gas", "bill", "mobile",
                "phone", "internet", "broadband", "dth", "cable", "insurance",
                "prepaid", "postpaid", "bsnl", "airtel", "jio", "vi", "vodafone", "books"
            ],
            "Travel": [
                "uber", "ola", "flight", "train", "fuel", "petrol", "diesel",
                "irctc", "makemytrip", "goibibo", "booking", "taxi", "cab",
                "metro", "bus", "railway", "airport", "parking"
            ],
            "Shopping": [
                "amazon", "flipkart", "myntra", "ekart", "shopping", "mall",
                "store", "shop", "retail", "purchase", "buy", "order"
            ],
            "Entertainment": [
                "movie", "netflix", "spotify", "game", "gaming", "theater",
                "cinema", "prime", "hotstar", "youtube", "music", "streaming"
            ]
        }
        
        # Check rules with priority (first match wins)
        for cat, keywords in rules.items():
            if any(keyword in text for keyword in keywords):
                return cat
        
        return None

    def categorize_transaction(self,row: pd.Series) -> str:
        """
        Complete categorization pipeline:
        1. Rule-based (high precision)
        2. ML Classifier (if trained)
        3. Semantic similarity fallback
        """
        # Step 1: Rule-based categorization (highest priority)
        cat = self.rule_based_category(row)
        if cat:
            return cat
        
        # Ultimate fallback
        return "P2P"  # Default category

    # Apply categorization to dataframe
    def categorize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Categorize all transactions in dataframe"""
        df = df.copy()
        df['Category'] = df.apply(
            lambda row: self.categorize_transaction(row),
            axis=1
        )
        return df