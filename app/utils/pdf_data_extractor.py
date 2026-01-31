"""
UPI Transaction PDF to CSV Converter
Extracts transaction details from bank statement PDFs and converts to structured CSV format
"""

# Install required libraries (run once)
# !pip install PyPDF2 pdfplumber pandas

import re
import pandas as pd
import pdfplumber
from datetime import datetime
from typing import List, Dict, Optional
import PyPDF2

class UPITransactionExtractor:
    """Extract UPI transactions from PDF bank statements"""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.transactions = []
        
    def extract_text_pdfplumber(self) -> str:
        """Extract text using pdfplumber (recommended for complex PDFs)"""
        text = ""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting with pdfplumber: {e}")
        return text
    
    def extract_text_pypdf2(self) -> str:
        """Extract text using PyPDF2 (fallback method)"""
        text = ""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting with PyPDF2: {e}")
        return text
    
    def parse_transaction_block(self, block: str) -> Optional[Dict]:
        """Parse a single transaction block into structured data"""
        
        # Initialize transaction dictionary
        transaction = {
            'Date': None,
            'Time': None,
            'Description': None,
            'Type': None,
            'Amount': None,
            'Transaction_ID': None,
            # 'UTR_No': None,
            'Paid_By': None,
            'Paid_To': None
        }
        
        # Extract Date (various formats)
        date_patterns = [
            r'([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4})',  # Dec 30, 2025
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})',       # 30-12-2025 or 30/12/2025
            r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})'        # 2025-12-30
        ]
        for pattern in date_patterns:
            date_match = re.search(pattern, block)
            if date_match:
                transaction['Date'] = date_match.group(1)
                break
        
        # Extract Time
        time_match = re.search(r'(\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)?)', block)
        if time_match:
            transaction['Time'] = time_match.group(1)
        
        # Extract Transaction Type (DEBIT/CREDIT)
        type_match = re.search(r'\b(DEBIT|CREDIT|Dr|Cr)\b', block, re.IGNORECASE)
        if type_match:
            transaction['Type'] = type_match.group(1).upper()
            if transaction['Type'] in ['DR', 'DEBIT']:
                transaction['Type'] = 'DEBIT'
            elif transaction['Type'] in ['CR', 'CREDIT']:
                transaction['Type'] = 'CREDIT'
        
        # Extract Amount
        amount_patterns = [
            r'₹\s*([\d,]+\.?\d*)',           # ₹12 or ₹1,234.56
            r'Rs\.?\s*([\d,]+\.?\d*)',       # Rs. 12 or Rs 1,234.56
            r'INR\s*([\d,]+\.?\d*)',         # INR 12
            r'\b([\d,]+\.?\d*)\s*(?=DEBIT|CREDIT|Dr|Cr)'  # 12 DEBIT
        ]
        for pattern in amount_patterns:
            amount_match = re.search(pattern, block)
            if amount_match:
                amount_str = amount_match.group(1).replace(',', '')
                try:
                    transaction['Amount'] = float(amount_str)
                    break
                except ValueError:
                    continue
        
        # Extract Transaction ID - Enhanced for mobile recharge (NX format)
        trans_id_patterns = [
            r'Transaction\s+ID[:\s]*(NX\d+)',  # Mobile recharge: NX25120319191077991889000
            r'Transaction\s+ID[:\s]*(T\d+)',   # Regular: T2512041336107344221872
            r'Transaction\s+ID[:\s]*([A-Z]*\d{20,})', # Long numeric IDs with optional prefix
        ]
        for pattern in trans_id_patterns:
            trans_id_match = re.search(pattern, block, re.IGNORECASE)
            if trans_id_match:
                transaction['Transaction_ID'] = trans_id_match.group(1)
                break
        
        # Extract UTR Number
        # utr_match = re.search(r'UTR\s+No\.?[:\s]*(\d+)', block, re.IGNORECASE)
        # if utr_match:
        #     transaction['UTR_No'] = utr_match.group(1)
        
        # Check for Mobile Recharge transactions
        mobile_recharge_match = re.search(r'Mobile\s+recharged?\s+(\d+)', block, re.IGNORECASE)
        if mobile_recharge_match:
            mobile_number = mobile_recharge_match.group(1)
            transaction['Paid_To'] = f"Mobile recharge {mobile_number}"
            transaction['Description'] = transaction['Paid_To']
            
            # Extract Jio Prepaid Reference if present
            jio_ref_match = re.search(r'Jio\s+Prepaid\s+Reference\s+ID\s+(\d+)', block, re.IGNORECASE)
            if jio_ref_match:
                transaction['Description'] += f" (Ref: {jio_ref_match.group(1)})"
        
        # Extract "Paid to" information (if not mobile recharge)
        if not transaction['Paid_To']:
            # Enhanced pattern to capture full names including the last transaction on a page
            paid_to_patterns = [
                r'Paid\s+to\s+([A-Za-z\s]+?)(?=\s*Transaction\s+ID|\s*UTR\s+No|\s*DEBIT|\s*CREDIT|\s*Page\s+\d+)',
                r'Paid\s+to\s+([^\n]+?)(?:\s+Transaction|\s+DEBIT|\s+CREDIT|$)'
            ]
            for pattern in paid_to_patterns:
                try:
                    paid_to_match = re.search(pattern, block, re.IGNORECASE | re.DOTALL)
                    if paid_to_match:
                        paid_to = paid_to_match.group(1).strip()
                        # Clean up the name - remove page markers and extra whitespace
                        paid_to = re.sub(r'\s*Page\s+\d+.*?$', '', paid_to, flags=re.IGNORECASE)
                        paid_to = re.sub(r'\s+', ' ', paid_to).strip()
                        if paid_to:
                            transaction['Paid_To'] = paid_to
                            transaction['Description'] = f"Paid to {paid_to}"
                            break
                except Exception:
                    continue
        
        # Extract "Received from" for CREDIT transactions
        if transaction['Type'] == 'CREDIT' and not transaction['Paid_To']:
            received_from_patterns = [
                r'Received\s+from\s+([A-Za-z\s]+?)(?=\s*Transaction\s+ID|\s*UTR\s+No|\s*CREDIT|\s*Page\s+\d+)',
                r'Received\s+from\s+([^\n]+?)(?:\s+Transaction|\s+CREDIT|$)'
            ]
            for pattern in received_from_patterns:
                try:
                    received_match = re.search(pattern, block, re.IGNORECASE | re.DOTALL)
                    if received_match:
                        received_from = received_match.group(1).strip()
                        # Clean up the name
                        received_from = re.sub(r'\s*Page\s+\d+.*?$', '', received_from, flags=re.IGNORECASE)
                        received_from = re.sub(r'\s+', ' ', received_from).strip()
                        if received_from:
                            transaction['Paid_To'] = received_from
                            transaction['Description'] = f"Received from {received_from}"
                            break
                except Exception:
                    continue
        
        # Extract "Paid by" information - Enhanced to capture full names
        paid_by_patterns = [
            r'Paid\s+by\s+([A-Za-z\s]+?)(?=\s*Transaction\s+ID|\s*UTR\s+No|\s*Page\s+\d+|\s*$)',
            r'Paid\s+by\s+([^\n]+?)(?:\s*$)'
        ]
        for pattern in paid_by_patterns:
            try:
                paid_by_match = re.search(pattern, block, re.IGNORECASE | re.DOTALL)
                if paid_by_match:
                    paid_by = paid_by_match.group(1).strip()
                    # Clean up the name - remove page markers
                    paid_by = re.sub(r'\s*Page\s+\d+.*?$', '', paid_by, flags=re.IGNORECASE)
                    paid_by = re.sub(r'\s+', ' ', paid_by).strip()
                    if paid_by:
                        transaction['Paid_By'] = paid_by
                        break
            except Exception:
                continue
        
        # If we have at least date and amount, consider it valid
        if transaction['Date'] and transaction['Amount']:
            return transaction
        
        return None
    
    def extract_transactions(self) -> List[Dict]:
        """Extract all transactions from the PDF"""
        
        # Try pdfplumber first (better for complex layouts)
        print("Extracting text from PDF...")
        text = self.extract_text_pdfplumber()
        
        # Fallback to PyPDF2 if pdfplumber fails
        if not text or len(text.strip()) < 50:
            print("Trying PyPDF2 as fallback...")
            text = self.extract_text_pypdf2()
        
        if not text:
            print("Failed to extract text from PDF")
            return []
        
        print(f"Extracted {len(text)} characters of text")
        
        # Debug: Print first 500 characters
        print("\nFirst 500 characters of extracted text:")
        print(text[:500])
        print("\n" + "="*80 + "\n")
        
        # Split text into potential transaction blocks
        transaction_blocks = []
        
        # Method 1: Split by date patterns
        date_pattern = r'([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4}|\d{1,2}[-/]\d{1,2}[-/]\d{4})'
        parts = re.split(date_pattern, text)
        
        # Reconstruct blocks with their dates
        for i in range(1, len(parts), 2):
            if i + 1 < len(parts):
                block = parts[i] + parts[i + 1]
                transaction_blocks.append(block)
        
        print(f"Found {len(transaction_blocks)} potential transaction blocks")
        
        # Parse each block
        for idx, block in enumerate(transaction_blocks):
            transaction = self.parse_transaction_block(block)
            if transaction:
                self.transactions.append(transaction)
            else:
                # Debug: Show why a block failed
                if idx < 3:  # Only show first 3 failures
                    print(f"\nFailed to parse block {idx+1}:")
                    print(block[:200])
        
        return self.transactions
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert transactions to pandas DataFrame"""
        if not self.transactions:
            self.extract_transactions()
        
        df = pd.DataFrame(self.transactions)
        
        # Clean up and format
        if not df.empty:
            # Convert amount to numeric
            if 'Amount' in df.columns:
                df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
            
            # Parse dates
            if 'Date' in df.columns:
                try:
                    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
                except:
                    pass
        
        return df
    
    def save_to_csv(self, output_path: str = 'transactions.csv'):
        """Save transactions to CSV file"""
        df = self.to_dataframe()
        df.to_csv(output_path, index=False)
        print(f"Transactions saved to {output_path}")
        return df