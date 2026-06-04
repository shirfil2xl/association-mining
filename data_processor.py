import pandas as pd
import numpy as np
from typing import Optional, Dict, List
import traceback


class DataProcessor:
    """Process and validate transaction data from CSV files"""

    def __init__(self):
        self.data = None
        self.transactions = None
        self.items = None
        self.transaction_count = 0
        self.item_count = 0

    def load_data(self, filepath: str) -> Optional[pd.DataFrame]:
        """
        Load and process CSV file
        
        Args:
            filepath: Path to CSV file
            
        Returns:
            Processed transaction data or None if error
        """
        try:
            # Read CSV
            df = pd.read_csv(filepath)

            # Validate columns
            if df.shape[1] < 2:
                print("Error: CSV must have at least 2 columns (TransactionID and Item)")
                return None

            # Get column names
            transaction_col = df.columns[0]
            item_col = df.columns[1]

            # Rename columns for consistency
            df = df.rename(columns={
                transaction_col: 'TransactionID',
                item_col: 'Item'
            })

            # Remove rows with missing values
            df = df.dropna()

            # Remove duplicates within same transaction
            df = df.drop_duplicates()

            # Strip whitespace
            df['TransactionID'] = df['TransactionID'].astype(str).str.strip()
            df['Item'] = df['Item'].astype(str).str.strip()

            # Remove empty items
            df = df[df['Item'] != '']

            if len(df) == 0:
                print("Error: No valid data after processing")
                return None

            self.data = df
            self._prepare_transactions()

            print(f"✓ Data loaded successfully")
            print(f"  Transactions: {self.transaction_count}")
            print(f"  Unique Items: {self.item_count}")
            print(f"  Total Records: {len(df)}")

            return df

        except Exception as e:
            print(f"Error loading data: {str(e)}")
            traceback.print_exc()
            return None

    def _prepare_transactions(self):
        """Prepare transaction lists for mining"""
        try:
            # Group items by transaction
            self.transactions = self.data.groupby('TransactionID')['Item'].apply(list).values.tolist()
            self.transaction_count = len(self.transactions)
            self.items = set(self.data['Item'].unique())
            self.item_count = len(self.items)

        except Exception as e:
            print(f"Error preparing transactions: {str(e)}")

    def get_statistics(self) -> Dict:
        """Get statistics about the dataset"""
        try:
            if self.data is None:
                return {'error': 'No data loaded'}

            stats = {
                'total_transactions': self.transaction_count,
                'unique_items': self.item_count,
                'total_records': len(self.data),
                'avg_items_per_transaction': round(len(self.data) / self.transaction_count, 2),
                'items_list': sorted(list(self.items))[:50]
            }

            # Item frequencies
            item_freq = self.data['Item'].value_counts().to_dict()
            stats['top_items'] = dict(sorted(
                item_freq.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:10])

            return stats

        except Exception as e:
            print(f"Error getting statistics: {str(e)}")
            return {'error': str(e)}

    def get_transactions(self) -> Optional[List[List[str]]]:
        """Get transactions as list of lists"""
        return self.transactions

    def validate_data_quality(self) -> Dict:
        """Check data quality metrics"""
        try:
            if self.data is None:
                return {'error': 'No data loaded'}

            quality = {
                'missing_values': int(self.data.isnull().sum().sum()),
                'duplicate_records': int(self.data.duplicated().sum()),
                'empty_items': int((self.data['Item'] == '').sum()),
                'data_quality_score': 'Good'
            }

            if quality['missing_values'] > 0 or quality['duplicate_records'] > 0:
                quality['data_quality_score'] = 'Fair'

            return quality

        except Exception as e:
            return {'error': str(e)}

    def filter_by_item_frequency(self, min_frequency: int) -> Optional[pd.DataFrame]:
        """
        Filter items by minimum frequency
        
        Args:
            min_frequency: Minimum number of occurrences
            
        Returns:
            Filtered DataFrame
        """
        try:
            if self.data is None:
                return None

            item_counts = self.data['Item'].value_counts()
            frequent_items = item_counts[item_counts >= min_frequency].index.tolist()
            
            filtered_data = self.data[self.data['Item'].isin(frequent_items)].copy()
            return filtered_data

        except Exception as e:
            print(f"Error filtering data: {str(e)}")
            return None
