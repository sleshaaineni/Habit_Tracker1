#!/bin/bash

echo "🔄 Updating database with new features..."

source venv/bin/activate

# Backup old database if exists
if [ -f "instance/tasks.db" ]; then
    cp instance/tasks.db instance/tasks.db.backup
    echo "✅ Backup created"
fi

# Recreate database with new models
python3 << EOF
from app import app, db
with app.app_context():
    db.drop_all()
    db.create_all()
    print('✅ Database updated with new models')
EOF

echo "✅ Update complete!"
echo ""
echo "New features added:"
echo "  - Eisenhower Matrix for task prioritization"
echo "  - Bookmarks, Notes, and Journals"
echo "  - Finance Tracker (Spending & Saving)"
echo "  - Comprehensive Analytics Dashboard"
