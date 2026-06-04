import pandas as pd
import numpy as np
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from typing import Optional, List, Dict
import traceback


class AssociationMiner:
    """Mine association rules using Apriori algorithm"""

    def __init__(self, min_support: float = 0.05, min_confidence: float = 0.6, min_lift: float = 1.0):
        """
        Initialize miner with parameters
        
        Args:
            min_support: Minimum support threshold (0-1)
            min_confidence: Minimum confidence threshold (0-1)
            min_lift: Minimum lift threshold (>= 1.0)
        """
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.min_lift = min_lift
        self.frequent_itemsets = None
        self.rules = None

    def mine(self, data: pd.DataFrame) -> Optional[List[Dict]]:
        """
        Mine association rules from transaction data
        
        Args:
            data: DataFrame with TransactionID and Item columns
            
        Returns:
            List of association rules or None if error
        """
        try:
            # Group items by transaction
            transactions = data.groupby('TransactionID')['Item'].apply(list).values.tolist()
            
            if len(transactions) == 0:
                print("No transactions to analyze")
                return None

            # Convert to one-hot encoded DataFrame
            te = TransactionEncoder()
            te_ary = te.fit(transactions).transform(transactions)
            df_encoded = pd.DataFrame(te_ary, columns=te.columns_)

            # Find frequent itemsets
            self.frequent_itemsets = apriori(
                df_encoded, 
                min_support=self.min_support, 
                use_colnames=True
            )

            if len(self.frequent_itemsets) == 0:
                print(f"No frequent itemsets found with min_support={self.min_support}")
                return []

            # Generate association rules
            self.rules = association_rules(
                self.frequent_itemsets,
                metric="confidence",
                min_threshold=self.min_confidence
            )

            if len(self.rules) == 0:
                print(f"No rules found with min_confidence={self.min_confidence}")
                return []

            # Filter by lift
            self.rules = self.rules[self.rules['lift'] >= self.min_lift]

            if len(self.rules) == 0:
                print(f"No rules found with min_lift={self.min_lift}")
                return []

            # Format results
            results = self._format_results()

            print(f"✓ Analysis complete!")
            print(f"  Frequent Itemsets: {len(self.frequent_itemsets)}")
            print(f"  Association Rules: {len(self.rules)}")

            return results

        except Exception as e:
            print(f"Error during mining: {str(e)}")
            traceback.print_exc()
            return None

    def _format_results(self) -> List[Dict]:
        """Format association rules for API response"""
        try:
            results = []

            for idx, row in self.rules.iterrows():
                # Convert frozensets to lists
                antecedents = list(row['antecedents'])
                consequents = list(row['consequents'])

                rule = {
                    'id': idx,
                    'antecedents': antecedents,
                    'consequents': consequents,
                    'support': round(row['support'], 4),
                    'confidence': round(row['confidence'], 4),
                    'lift': round(row['lift'], 4),
                    'leverage': round(row['leverage'], 4),
                    'conviction': round(row['conviction'], 4) if row['conviction'] != np.inf else float('inf'),
                    'rule_string': f"{' & '.join(antecedents)} → {' & '.join(consequents)}"
                }

                results.append(rule)

            # Sort by lift (descending)
            results = sorted(results, key=lambda x: x['lift'], reverse=True)

            return results

        except Exception as e:
            print(f"Error formatting results: {str(e)}")
            return []

    def get_frequent_itemsets(self) -> Optional[pd.DataFrame]:
        """Get frequent itemsets"""
        return self.frequent_itemsets

    def get_rules(self) -> Optional[pd.DataFrame]:
        """Get association rules DataFrame"""
        return self.rules

    def get_top_rules(self, n: int = 10, sort_by: str = 'lift') -> Optional[List[Dict]]:
        """
        Get top N rules sorted by metric
        
        Args:
            n: Number of top rules
            sort_by: Metric to sort by ('lift', 'confidence', 'support')
            
        Returns:
            List of top rules
        """
        try:
            if self.rules is None or len(self.rules) == 0:
                return []

            sorted_rules = self.rules.sort_values(sort_by, ascending=False).head(n)
            return self._format_results_from_df(sorted_rules)

        except Exception as e:
            print(f"Error getting top rules: {str(e)}")
            return []

    def _format_results_from_df(self, df: pd.DataFrame) -> List[Dict]:
        """Format DataFrame of rules to list of dicts"""
        results = []

        for idx, row in df.iterrows():
            antecedents = list(row['antecedents'])
            consequents = list(row['consequents'])

            rule = {
                'id': idx,
                'antecedents': antecedents,
                'consequents': consequents,
                'support': round(row['support'], 4),
                'confidence': round(row['confidence'], 4),
                'lift': round(row['lift'], 4),
                'leverage': round(row['leverage'], 4),
                'conviction': round(row['conviction'], 4) if row['conviction'] != np.inf else float('inf'),
                'rule_string': f"{' & '.join(antecedents)} → {' & '.join(consequents)}"
            }

            results.append(rule)

        return results

    def filter_rules_by_items(self, items: List[str]) -> Optional[List[Dict]]:
        """
        Filter rules containing specific items
        
        Args:
            items: List of items to filter by
            
        Returns:
            Filtered rules
        """
        try:
            if self.rules is None:
                return []

            items_set = set(items)
            filtered = self.rules[
                self.rules['antecedents'].apply(lambda x: bool(x & items_set)) |
                self.rules['consequents'].apply(lambda x: bool(x & items_set))
            ]

            return self._format_results_from_df(filtered)

        except Exception as e:
            print(f"Error filtering rules: {str(e)}")
            return []

    def get_rules_for_item(self, item: str, as_antecedent: bool = True) -> Optional[List[Dict]]:
        """
        Get rules where item is antecedent or consequent
        
        Args:
            item: Item to search for
            as_antecedent: If True, find rules where item is antecedent
            
        Returns:
            Matching rules
        """
        try:
            if self.rules is None:
                return []

            if as_antecedent:
                filtered = self.rules[self.rules['antecedents'].apply(lambda x: item in x)]
            else:
                filtered = self.rules[self.rules['consequents'].apply(lambda x: item in x)]

            return self._format_results_from_df(filtered)

        except Exception as e:
            print(f"Error getting rules for item: {str(e)}")
            return []

    def generate_recommendations(self, purchased_items: List[str]) -> Optional[List[Dict]]:
        """
        Generate product recommendations based on purchased items
        
        Args:
            purchased_items: List of items customer bought
            
        Returns:
            Recommended items with confidence
        """
        try:
            if self.rules is None or len(self.rules) == 0:
                return []

            purchased_set = set(purchased_items)
            recommendations = {}

            for idx, row in self.rules.iterrows():
                if purchased_set & row['antecedents']:  # Match with purchased items
                    for item in row['consequents']:
                        if item not in purchased_set:
                            if item not in recommendations:
                                recommendations[item] = {
                                    'item': item,
                                    'confidence': row['confidence'],
                                    'lift': row['lift'],
                                    'count': 1
                                }
                            else:
                                recommendations[item]['confidence'] = max(
                                    recommendations[item]['confidence'],
                                    row['confidence']
                                )
                                recommendations[item]['count'] += 1

            # Sort by confidence and lift
            sorted_recs = sorted(
                recommendations.values(),
                key=lambda x: (x['confidence'], x['lift']),
                reverse=True
            )

            return sorted_recs[:10]  # Top 10 recommendations

        except Exception as e:
            print(f"Error generating recommendations: {str(e)}")
            return []
