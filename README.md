# Sales Order Grid Export

This project provides a script to export the `sales_order_grid` table data from a Magento database for the last 30 days.

## Setup

1. Make sure you have Python 3.6+ installed on your system.

2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

3. The database credentials are stored in the `.env` file. Make sure this file is properly configured.

## Usage

Simply run the Python script:

```
python export_orders.py
```

The script will:
1. Connect to the database using credentials from the `.env` file
2. Export orders from the `sales_order_grid` table for the last 30 days
3. Save the data to a CSV file in the `exports` directory

## Customization

You can modify the following parameters in the `export_orders.py` file:
- `days`: Number of days to look back (default: 30)
- `batch_size`: Number of records to fetch in each batch (default: 1000)
- `output_dir`: Directory where the exported files will be saved (default: './exports')

## Logs

The script creates a log file `order_export.log` with information about the export process.
