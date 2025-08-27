import os
from flask import Flask, jsonify, request
from google.cloud import bigquery

app = Flask(__name__)

# Initialize BigQuery client
client = bigquery.Client()

@app.route('/')
def home():
    return jsonify({"message": "BigQuery API is running"}), 200

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy"}), 200

@app.route('/query', methods=['POST'])
def query_bigquery():
    try:
        # Get query from request body
        data = request.get_json()
        query_string = data.get('query')
        
        if not query_string:
            return jsonify({"error": "No query provided"}), 400
        
        # Run BigQuery query
        query_job = client.query(query_string)
        results = query_job.result()
        
        # Convert results to list of dictionaries
        rows = []
        for row in results:
            rows.append(dict(row))
        
        return jsonify({
            "data": rows,
            "total_rows": results.total_rows
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/dataset/<dataset_id>/table/<table_id>')
def get_table_data(dataset_id, table_id):
    try:
        # Get query parameters
        limit = request.args.get('limit', default=100, type=int)
        offset = request.args.get('offset', default=0, type=int)
        
        query = f"""
        SELECT *
        FROM `{client.project}.{dataset_id}.{table_id}`
        LIMIT {limit}
        OFFSET {offset}
        """
        
        query_job = client.query(query)
        results = query_job.result()
        
        rows = []
        for row in results:
            rows.append(dict(row))
        
        return jsonify({
            "data": rows,
            "limit": limit,
            "offset": offset
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# This is important for Cloud Run
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))