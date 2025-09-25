#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Sales Order Grid Export Script
This script exports the sales_order_grid table data from the last 30 days
to a CSV file.
"""

import os
import sys
import pymysql
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime, timedelta
import logging
from tqdm import tqdm

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("order_export.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def load_env_variables():
    """Load environment variables from .env file"""
    load_dotenv()
    
    # Get database connection parameters from environment variables
    db_config = {
        'host': os.getenv('MAGENTO_REPLICA_HOST'),
        'user': os.getenv('MAGENTO_REPLICA_USER'),
        'password': os.getenv('MAGENTO_REPLICA_PASS'),
        'db': os.getenv('MAGENTO_REPLICA_DB'),
        'port': int(os.getenv('MAGENTO_REPLICA_PORT', 3306)),
        'charset': 'utf8mb4',
        'cursorclass': pymysql.cursors.DictCursor
    }
    
    # Validate all required parameters are present
    required_params = ['host', 'user', 'password', 'db']
    missing_params = [param for param in required_params if not db_config[param]]
    
    if missing_params:
        logger.error(f"Missing required environment variables: {', '.join(missing_params)}")
        sys.exit(1)
    
    return db_config

def connect_to_database(db_config):
    """Establish a database connection"""
    try:
        connection = pymysql.connect(**db_config)
        logger.info("Successfully connected to database")
        return connection
    except Exception as e:
        logger.error(f"Database connection failed: {str(e)}")
        sys.exit(1)

def export_sales_order_grid(connection, days=30, batch_size=1000):
    """
    Export data from sales_order_grid table for the specified number of days
    
    Args:
        connection: Database connection object
        days: Number of days to look back (default: 30)
        batch_size: Number of records to fetch in each batch (default: 1000)
    
    Returns:
        DataFrame containing the exported data
    """
    try:
        # Calculate the date 30 days ago
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        formatted_start_date = start_date.strftime('%Y-%m-%d 00:00:00')
        formatted_end_date = end_date.strftime('%Y-%m-%d 23:59:59')
        
        logger.info(f"Exporting orders from {formatted_start_date} to {formatted_end_date}")
        
        # Get total number of records for progress tracking
        with connection.cursor() as cursor:
            count_query = """
                SELECT COUNT(*) as total 
                FROM sales_order_grid 
                WHERE created_at BETWEEN %s AND %s
            """
            cursor.execute(count_query, (formatted_start_date, formatted_end_date))
            total_records = cursor.fetchone()['total']
            
            if total_records == 0:
                logger.warning("No orders found in the specified date range")
                return pd.DataFrame()
            
            logger.info(f"Found {total_records} orders to export")
            
            # Get column names for the table
            cursor.execute("DESCRIBE sales_order_grid")
            columns = [row['Field'] for row in cursor.fetchall()]
            
            all_data = []
            offset = 0
            
            # Create progress bar
            progress_bar = tqdm(total=total_records, desc="Exporting orders")
            
            # Fetch data in batches to avoid memory issues
            while True:
                query = f"""
                    SELECT * 
                    FROM sales_order_grid 
                    WHERE created_at BETWEEN %s AND %s
                    ORDER BY entity_id 
                    LIMIT {batch_size} OFFSET {offset}
                """
                
                cursor.execute(query, (formatted_start_date, formatted_end_date))
                batch_data = cursor.fetchall()
                
                if not batch_data:
                    break
                    
                all_data.extend(batch_data)
                batch_size = len(batch_data)
                offset += batch_size
                progress_bar.update(batch_size)
                
                if batch_size < batch_size or offset >= total_records:
                    break
            
            progress_bar.close()
            
            # Convert to DataFrame
            df = pd.DataFrame(all_data)
            
            logger.info(f"Successfully exported {len(df)} orders")
            return df
            
    except Exception as e:
        logger.error(f"Error exporting data: {str(e)}")
        return None

def save_to_csv(df, output_dir="./exports"):
    """Save DataFrame to CSV file"""
    try:
        # Create export directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.join(output_dir, f"sales_order_grid_export_{timestamp}.csv")
        
        # Save to CSV
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"Data exported successfully to {filename}")
        return filename
    except Exception as e:
        logger.error(f"Error saving to CSV: {str(e)}")
        return None

def main():
    """Main function"""
    try:
        # Load environment variables
        db_config = load_env_variables()
        
        # Connect to database
        connection = connect_to_database(db_config)
        
        # Export data
        df = export_sales_order_grid(connection, days=30)
        
        # Close database connection
        connection.close()
        
        if df is not None and not df.empty:
            # Save data to CSV
            save_to_csv(df)
            logger.info("Export process completed successfully")
        else:
            logger.warning("No data to export")
    except Exception as e:
        logger.error(f"Export process failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
