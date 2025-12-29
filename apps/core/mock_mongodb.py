"""
Mock MongoDB implementation for development when MongoDB is not available
"""

import json
import os
from datetime import datetime
from pathlib import Path


class MockMongoDatabase:
    """Simple file-based mock for MongoDB during development"""
    
    def __init__(self, db_name='smart_expense_manager'):
        self.db_name = db_name
        self.data_dir = Path(__file__).parent.parent.parent / 'data' / 'mock_db'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.collections = {}
    
    def get_collection_file(self, collection_name):
        return self.data_dir / f"{collection_name}.json"
    
    def load_collection(self, collection_name):
        file_path = self.get_collection_file(collection_name)
        if file_path.exists():
            try:
                with open(file_path, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_collection(self, collection_name, data):
        file_path = self.get_collection_file(collection_name)
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def find_one(self, collection_name, query=None):
        data = self.load_collection(collection_name)
        if not query:
            return data[0] if data else None
        
        for item in data:
            if self._matches_query(item, query):
                return item
        return None
    
    def find(self, collection_name, query=None):
        data = self.load_collection(collection_name)
        if not query:
            return data
        
        results = []
        for item in data:
            if self._matches_query(item, query):
                results.append(item)
        return results
    
    def insert_one(self, collection_name, document):
        data = self.load_collection(collection_name)
        
        # Add timestamp and ID if not present
        if 'created_at' not in document:
            document['created_at'] = datetime.utcnow().isoformat()
        if '_id' not in document:
            document['_id'] = f"mock_{len(data)}_{datetime.utcnow().timestamp()}"
        
        data.append(document)
        self.save_collection(collection_name, data)
        return document
    
    def update_one(self, collection_name, query, update):
        data = self.load_collection(collection_name)
        
        for i, item in enumerate(data):
            if self._matches_query(item, query):
                if '$set' in update:
                    item.update(update['$set'])
                else:
                    item.update(update)
                item['updated_at'] = datetime.utcnow().isoformat()
                data[i] = item
                self.save_collection(collection_name, data)
                return item
        return None
    
    def delete_one(self, collection_name, query):
        data = self.load_collection(collection_name)
        
        for i, item in enumerate(data):
            if self._matches_query(item, query):
                deleted_item = data.pop(i)
                self.save_collection(collection_name, data)
                return deleted_item
        return None
    
    def _matches_query(self, item, query):
        """Simple query matching for basic operations"""
        if not query:
            return True
        
        for key, value in query.items():
            if key not in item:
                return False
            if item[key] != value:
                return False
        return True


# Global mock database instance
mock_db = MockMongoDatabase()


def setup_mock_mongodb():
    """Setup mock MongoDB for development"""
    print("🔧 Setting up Mock MongoDB for development...")
    print(f"   Data will be stored in: {mock_db.data_dir}")
    
    # Create some sample data if collections are empty
    setup_sample_data()
    
    return mock_db


def setup_sample_data():
    """Create sample data for development"""
    # Create sample categories if none exist
    categories_file = mock_db.get_collection_file('expense_categories')
    if not categories_file.exists():
        sample_categories = [
            {
                "_id": "cat_1",
                "name": "Food & Dining",
                "description": "Restaurant and food expenses",
                "icon": "fas fa-utensils",
                "color": "#FF6B6B",
                "created_at": datetime.utcnow().isoformat()
            },
            {
                "_id": "cat_2", 
                "name": "Transportation",
                "description": "Travel and transport costs",
                "icon": "fas fa-car",
                "color": "#4ECDC4",
                "created_at": datetime.utcnow().isoformat()
            },
            {
                "_id": "cat_3",
                "name": "Shopping",
                "description": "General shopping expenses",
                "icon": "fas fa-shopping-bag", 
                "color": "#45B7D1",
                "created_at": datetime.utcnow().isoformat()
            }
        ]
        mock_db.save_collection('expense_categories', sample_categories)
        print("   📁 Created sample expense categories")