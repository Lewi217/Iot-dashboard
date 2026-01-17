from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta
import random
import threading
import time
import os

app = Flask(__name__)
CORS(app)

# Database configuration
DB_CONFIG = {
    'dbname': 'iot_monitoring',
    'user': 'yourusername',
    'password': 'yourpassword',  # Change this to your PostgreSQL password
    'host': 'localhost',
    'port': '5432'
}

def get_db_connection():
    """Create database connection"""
    return psycopg2.connect(**DB_CONFIG)

def init_database():
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Create sensor_data table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sensor_data (
                time TIMESTAMPTZ NOT NULL,
                sensor_id TEXT NOT NULL,
                location TEXT NOT NULL,
                temperature NUMERIC(5,2),
                humidity NUMERIC(5,2),
                air_quality INTEGER
            );
        """)
        
        # Convert to hypertable
        cur.execute("""
            SELECT create_hypertable('sensor_data', 'time', 
                if_not_exists => TRUE);
        """)
        
        # Create indexes
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_sensor_location 
            ON sensor_data (location, time DESC);
        """)
        
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_sensor_id 
            ON sensor_data (sensor_id, time DESC);
        """)
        
        conn.commit()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Error initializing database: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

@app.route('/api/sensors/data', methods=['POST'])
def insert_sensor_data():
    """Insert sensor data"""
    try:
        data = request.json
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO sensor_data 
            (time, sensor_id, location, temperature, humidity, air_quality)
            VALUES (NOW(), %s, %s, %s, %s, %s)
        """, (
            data['sensor_id'],
            data['location'],
            data['temperature'],
            data['humidity'],
            data['air_quality']
        ))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Data inserted'}), 201
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/sensors/data', methods=['GET'])
def get_sensor_data():
    """Retrieve sensor data with time range filtering"""
    try:
        location = request.args.get('location', 'all')
        time_range = request.args.get('range', '1h')  # 1h, 24h, 7d
        
        # Calculate time range
        time_map = {
            '1h': timedelta(hours=1),
            '24h': timedelta(hours=24),
            '7d': timedelta(days=7),
            '30d': timedelta(days=30)
        }
        
        time_delta = time_map.get(time_range, timedelta(hours=1))
        start_time = datetime.now() - time_delta
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        if location == 'all':
            cur.execute("""
                SELECT time, sensor_id, location, temperature, humidity, air_quality
                FROM sensor_data
                WHERE time >= %s
                ORDER BY time DESC
                LIMIT 1000
            """, (start_time,))
        else:
            cur.execute("""
                SELECT time, sensor_id, location, temperature, humidity, air_quality
                FROM sensor_data
                WHERE time >= %s AND location = %s
                ORDER BY time DESC
                LIMIT 1000
            """, (start_time, location))
        
        data = cur.fetchall()
        
        # Convert datetime to ISO format
        for row in data:
            row['time'] = row['time'].isoformat()
        
        cur.close()
        conn.close()
        
        return jsonify({'status': 'success', 'data': data}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/sensors/stats', methods=['GET'])
def get_sensor_stats():
    """Get statistical summaries"""
    try:
        location = request.args.get('location', 'all')
        time_range = request.args.get('range', '24h')
        
        time_map = {
            '1h': timedelta(hours=1),
            '24h': timedelta(hours=24),
            '7d': timedelta(days=7),
            '30d': timedelta(days=30)
        }
        
        time_delta = time_map.get(time_range, timedelta(hours=24))
        start_time = datetime.now() - time_delta
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        if location == 'all':
            cur.execute("""
                SELECT 
                    AVG(temperature) as avg_temp,
                    MIN(temperature) as min_temp,
                    MAX(temperature) as max_temp,
                    AVG(humidity) as avg_humidity,
                    MIN(humidity) as min_humidity,
                    MAX(humidity) as max_humidity,
                    AVG(air_quality) as avg_air_quality,
                    MIN(air_quality) as min_air_quality,
                    MAX(air_quality) as max_air_quality,
                    COUNT(*) as total_readings
                FROM sensor_data
                WHERE time >= %s
            """, (start_time,))
        else:
            cur.execute("""
                SELECT 
                    AVG(temperature) as avg_temp,
                    MIN(temperature) as min_temp,
                    MAX(temperature) as max_temp,
                    AVG(humidity) as avg_humidity,
                    MIN(humidity) as min_humidity,
                    MAX(humidity) as max_humidity,
                    AVG(air_quality) as avg_air_quality,
                    MIN(air_quality) as min_air_quality,
                    MAX(air_quality) as max_air_quality,
                    COUNT(*) as total_readings
                FROM sensor_data
                WHERE time >= %s AND location = %s
            """, (start_time, location))
        
        stats = cur.fetchone()
        
        # Convert Decimal to float
        if stats:
            for key in stats:
                if stats[key] is not None and key != 'total_readings':
                    stats[key] = float(stats[key])
        
        cur.close()
        conn.close()
        
        return jsonify({'status': 'success', 'data': stats}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/sensors/locations', methods=['GET'])
def get_locations():
    """Get list of sensor locations"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT DISTINCT location, COUNT(*) as sensor_count
            FROM sensor_data
            WHERE time >= NOW() - INTERVAL '1 day'
            GROUP BY location
            ORDER BY location
        """)
        
        locations = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify({'status': 'success', 'data': locations}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/sensors/aggregated', methods=['GET'])
def get_aggregated_data():
    """Get time-bucketed aggregated data for charts"""
    try:
        location = request.args.get('location', 'all')
        time_range = request.args.get('range', '24h')
        
        # Determine bucket size based on time range
        bucket_map = {
            '1h': '1 minute',
            '24h': '1 hour',
            '7d': '6 hours',
            '30d': '1 day'
        }
        
        bucket = bucket_map.get(time_range, '1 hour')
        
        time_map = {
            '1h': timedelta(hours=1),
            '24h': timedelta(hours=24),
            '7d': timedelta(days=7),
            '30d': timedelta(days=30)
        }
        
        time_delta = time_map.get(time_range, timedelta(hours=24))
        start_time = datetime.now() - time_delta
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        if location == 'all':
            cur.execute(f"""
                SELECT 
                    time_bucket(%s, time) as bucket,
                    AVG(temperature) as avg_temp,
                    AVG(humidity) as avg_humidity,
                    AVG(air_quality) as avg_air_quality
                FROM sensor_data
                WHERE time >= %s
                GROUP BY bucket
                ORDER BY bucket
            """, (bucket, start_time))
        else:
            cur.execute(f"""
                SELECT 
                    time_bucket(%s, time) as bucket,
                    AVG(temperature) as avg_temp,
                    AVG(humidity) as avg_humidity,
                    AVG(air_quality) as avg_air_quality
                FROM sensor_data
                WHERE time >= %s AND location = %s
                GROUP BY bucket
                ORDER BY bucket
            """, (bucket, start_time, location))
        
        data = cur.fetchall()
        
        # Convert data types
        for row in data:
            row['bucket'] = row['bucket'].isoformat()
            for key in ['avg_temp', 'avg_humidity', 'avg_air_quality']:
                if row[key] is not None:
                    row[key] = float(row[key])
        
        cur.close()
        conn.close()
        
        return jsonify({'status': 'success', 'data': data}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# Simulate sensor data generator (for demo purposes)
def generate_sensor_data():
    """Background thread to generate simulated sensor data"""
    locations = ['Office A', 'Office B', 'Warehouse', 'Server Room']
    sensor_ids = ['sensor_001', 'sensor_002', 'sensor_003', 'sensor_004']
    
    while True:
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            
            for i, location in enumerate(locations):
                temperature = round(random.uniform(18.0, 28.0), 2)
                humidity = round(random.uniform(30.0, 70.0), 2)
                air_quality = random.randint(50, 200)
                
                cur.execute("""
                    INSERT INTO sensor_data 
                    (time, sensor_id, location, temperature, humidity, air_quality)
                    VALUES (NOW(), %s, %s, %s, %s, %s)
                """, (sensor_ids[i], location, temperature, humidity, air_quality))
            
            conn.commit()
            cur.close()
            conn.close()
            
            time.sleep(10)  # Generate data every 10 seconds
        except Exception as e:
            print(f"Error generating sensor data: {e}")
            time.sleep(10)

if __name__ == '__main__':
    init_database()
    
    # Start data generator thread
    generator_thread = threading.Thread(target=generate_sensor_data, daemon=True)
    generator_thread.start()
    
    print("Starting Flask server on http://localhost:5000")
    print("Data generator running in background...")
    app.run(debug=True, port=5000, use_reloader=False)