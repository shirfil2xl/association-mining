#!/usr/bin/env python3
"""
Command-line interface for Association Mining Application
Useful for testing and local analysis without web server
"""

import argparse
import sys
from data_processor import DataProcessor
from association_miner import AssociationMiner
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description='Association Mining - CLI Interface',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py -f data.csv -s 0.05 -c 0.6
  python cli.py -f transactions.csv -s 0.1 -c 0.7 -l 1.5
  python cli.py -f data.csv -s 0.05 -c 0.6 --export results.csv
        """
    )

    parser.add_argument('-f', '--file', required=True, help='Path to CSV file')
    parser.add_argument('-s', '--support', type=float, default=0.05, 
                       help='Minimum support (default: 0.05)')
    parser.add_argument('-c', '--confidence', type=float, default=0.6, 
                       help='Minimum confidence (default: 0.6)')
    parser.add_argument('-l', '--lift', type=float, default=1.0, 
                       help='Minimum lift (default: 1.0)')
    parser.add_argument('--stats', action='store_true', 
                       help='Show data statistics only')
    parser.add_argument('--export', help='Export results to CSV file')
    parser.add_argument('--top', type=int, default=20, 
                       help='Show top N rules (default: 20)')
    parser.add_argument('--item', help='Filter rules by item')
    parser.add_argument('--recommend', nargs='+', 
                       help='Get recommendations for items')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Verbose output')

    args = parser.parse_args()

    try:
        # Load data
        print(f"Loading data from {args.file}...")
        processor = DataProcessor()
        data = processor.load_data(args.file)

        if data is None:
            print("ERROR: Failed to load data")
            sys.exit(1)

        # Show statistics
        print("\n" + "="*60)
        print("DATA STATISTICS")
        print("="*60)
        stats = processor.get_statistics()
        for key, value in stats.items():
            if key != 'items_list':
                print(f"{key:.<40} {value}")

        if args.stats:
            sys.exit(0)

        # Run mining
        print("\n" + "="*60)
        print("ASSOCIATION MINING")
        print("="*60)
        print(f"min_support={args.support}, min_confidence={args.confidence}, min_lift={args.lift}")

        miner = AssociationMiner(
            min_support=args.support,
            min_confidence=args.confidence,
            min_lift=args.lift
        )
        results = miner.mine(data)

        if not results:
            print("No association rules found with given parameters.")
            print("Try lowering min_support or min_confidence.")
            sys.exit(0)

        # Filter by item if specified
        if args.item:
            print(f"\nFiltering rules containing: {args.item}")
            results = miner.filter_rules_by_items([args.item])
            if not results:
                print(f"No rules found containing {args.item}")
                sys.exit(0)

        # Generate recommendations if specified
        if args.recommend:
            print(f"\nGenerating recommendations for: {args.recommend}")
            recommendations = miner.generate_recommendations(args.recommend)
            if recommendations:
                print("\nRecommended items:")
                for idx, rec in enumerate(recommendations, 1):
                    print(f"  {idx}. {rec['item']:<30} confidence={rec['confidence']:.2f}, lift={rec['lift']:.2f}")
            else:
                print("No recommendations found")
            sys.exit(0)

        # Display top rules
        print(f"\nTop {min(args.top, len(results))} Association Rules (sorted by Lift):")
        print("="*60)

        for idx, rule in enumerate(results[:args.top], 1):
            print(f"\nRule {idx}:")
            print(f"  {rule['rule_string']}")
            print(f"  Support:    {rule['support']:.4f}")
            print(f"  Confidence: {rule['confidence']:.4f}")
            print(f"  Lift:       {rule['lift']:.4f}")
            print(f"  Leverage:   {rule['leverage']:.4f}")

        # Export if specified
        if args.export:
            print(f"\n\nExporting results to {args.export}...")
            df = pd.DataFrame(results)
            df.to_csv(args.export, index=False)
            print(f"✓ Exported {len(results)} rules to {args.export}")

        print("\n" + "="*60)
        print(f"Analysis complete! Found {len(results)} association rules.")
        print("="*60)

    except Exception as e:
        print(f"ERROR: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
