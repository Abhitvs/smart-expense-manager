# Smart Expense Manager

A comprehensive expense tracking and management application built with Django and MongoDB, featuring AI-powered categorization, receipt OCR, expense splitting, and advanced analytics.

## 🚀 Features

### Core Features
- **User Management**: Complete user authentication, profiles, and preferences
- **Expense Tracking**: Add, edit, delete expenses with rich metadata
- **Receipt OCR**: Extract data from receipt images using Tesseract
- **AI Categorization**: Automatic expense categorization using OpenAI
- **Budget Management**: Set and track budgets with smart alerts
- **Expense Splitting**: Google Pay-style expense splitting with friends
- **Analytics Dashboard**: Comprehensive charts and insights
- **Export Capabilities**: Export data in CSV, Excel, PDF formats

### AI-Powered Features
- **Smart Categorization**: AI-powered expense categorization
- **Spending Insights**: Personalized spending pattern analysis
- **Budget Predictions**: Predictive budget analysis
- **Anomaly Detection**: Unusual spending pattern alerts
- **Receipt Processing**: Automated data extraction from receipts

### Social Features
- **Expense Splitting**: Split bills with friends and family
- **Contact Management**: Manage contacts for expense splitting
- **Group Expenses**: Create groups for recurring expense sharing
- **Settlement Tracking**: Track payments and settlements
- **Notifications**: Real-time notifications for splits and payments

## 🛠️ Technology Stack

### Backend
- **Django 4.2+**: Web framework
- **MongoDB**: Database (with MongoEngine ODM)
- **Python 3.9+**: Programming language
- **Django REST Framework**: API development
- **Celery**: Background task processing
- **Redis**: Caching and task queue

### AI & ML
- **OpenAI API**: GPT-based expense categorization and insights
- **Tesseract OCR**: Receipt text extraction
- **Pillow**: Image processing

### Frontend
- **Bootstrap 5**: Responsive UI framework
- **Chart.js**: Data visualization
- **JavaScript**: Dynamic interactions
- **Custom CSS**: Modern design aesthetics

### Infrastructure
- **GridFS**: File storage for receipts and images
- **WhiteNoise**: Static file serving
- **Gunicorn**: WSGI server

## 📁 Project Structure

```
smart_expense_manager/
├── config/                 # Django configuration
│   ├── settings/          # Environment-specific settings
│   ├── urls.py           # URL routing
│   ├── wsgi.py           # WSGI configuration
│   └── asgi.py           # ASGI configuration
├── apps/                  # Django applications
│   ├── accounts/         # User management
│   ├── expenses/         # Expense tracking
│   ├── ai_engine/        # AI features
│   ├── splitting/        # Expense splitting
│   ├── analytics/        # Analytics and reports
│   └── core/             # Core utilities
├── static/               # Static files
│   ├── css/             # Stylesheets
│   ├── js/              # JavaScript
│   ├── images/          # Images
│   └── vendor/          # Third-party assets
├── templates/            # HTML templates
│   ├── base/            # Base templates
│   ├── accounts/        # User templates
│   ├── expenses/        # Expense templates
│   ├── splitting/       # Splitting templates
│   ├── analytics/       # Analytics templates
│   └── partials/        # Partial templates
├── media/                # Uploaded files
│   ├── receipts/        # Receipt images
│   ├── avatars/         # User avatars
│   └── exports/         # Generated exports
├── utils/                # Utility functions
├── fixtures/             # Sample data
└── docs/                 # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- MongoDB 4.4+
- Node.js (for frontend dependencies)
- Tesseract OCR
- Redis (for caching and Celery)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/smart-expense-manager.git
   cd smart-expense-manager
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment setup**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **MongoDB setup**
   ```bash
   python mongodb_setup.py
   ```

6. **Run the application**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open http://localhost:8000
   - Login with demo credentials: demo@smartexpense.com / demo123

### Environment Variables

Create a `.env` file with the following variables:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
MONGODB_URI=mongodb://localhost:27017/smart_expense_manager
OPENAI_API_KEY=your-openai-api-key-here
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
REDIS_URL=redis://localhost:6379/0
TESSERACT_CMD_PATH=tesseract
```

## 📊 Database Models

### User Management
- **UserProfile**: User accounts and preferences
- **Contact**: Contact management for splitting
- **UserSession**: Session management
- **PasswordResetToken**: Password recovery

### Expense Management
- **Expense**: Core expense records
- **ExpenseCategory**: Expense categories
- **Budget**: Budget management
- **RecurringExpense**: Recurring expense templates

### Expense Splitting
- **SplitExpense**: Split expense records
- **SplitParticipant**: Participants in splits
- **SplitPayment**: Payment tracking
- **ExpenseGroup**: Group management
- **Settlement**: Inter-user settlements

### AI Engine
- **OCRResult**: Receipt OCR processing results
- **AICategorizationResult**: AI categorization results
- **SpendingPattern**: Analyzed spending patterns
- **BudgetPrediction**: Budget predictions
- **AIModelPerformance**: Model performance tracking

### Analytics
- **AnalyticsReport**: Generated reports
- **ExpenseAnalytics**: Processed analytics data
- **BudgetAnalytics**: Budget performance analytics
- **ExportHistory**: Export tracking
- **DashboardWidget**: Dashboard configurations

## 🎨 UI/UX Design

### Design Philosophy
- **Modern & Clean**: Card-based layouts with glass morphism
- **Mobile-First**: Responsive design for all devices
- **Intuitive Navigation**: Easy-to-use interface
- **Data Visualization**: Rich charts and graphs

### Color Scheme
- **Primary**: #2C5F89 (Deep Blue)
- **Secondary**: #28A745 (Success Green)
- **Accent**: #FD7E14 (Warning Orange)
- **Danger**: #DC3545 (Error Red)
- **Background**: #F8F9FA (Light Gray)

### Key Features
- Collapsible sidebar navigation
- Floating action buttons
- Modal-based forms
- Toast notifications
- Interactive charts
- Progressive web app capabilities

## 🤖 AI Features

### Receipt OCR
- **Engine**: Tesseract OCR
- **Supported Formats**: JPG, PNG, PDF
- **Extraction**: Merchant name, amount, date, items
- **Confidence Scoring**: Quality assessment

### Smart Categorization
- **Engine**: OpenAI GPT-3.5/4
- **Training**: User feedback learning
- **Confidence**: Scoring and alternatives
- **Customization**: User preference adaptation

### Spending Insights
- **Pattern Analysis**: Daily, weekly, monthly patterns
- **Anomaly Detection**: Unusual spending alerts
- **Recommendations**: Personalized saving tips
- **Predictions**: Budget forecasting

## 💰 Expense Splitting

### Split Types
- **Equal Split**: Divide equally among participants
- **Custom Amount**: Specify exact amounts
- **Percentage**: Split by percentage

### Features
- Contact integration
- Non-user participant support
- Settlement tracking
- Payment reminders
- Group expense management
- Multi-currency support (planned)

## 📈 Analytics & Reports

### Dashboard Widgets
- Expense overview cards
- Category breakdown charts
- Spending trend graphs
- Budget progress bars
- Recent transactions
- AI insights panel

### Report Types
- Expense summaries
- Category analysis
- Trend analysis
- Budget performance
- Split expense reports
- Custom reports

### Export Formats
- CSV files
- Excel spreadsheets
- PDF reports
- JSON data

## 🔧 Development

### Running Tests
```bash
python manage.py test
```

### Code Quality
```bash
flake8 .
black .
isort .
```

### Database Operations
```bash
# Reset database
python mongodb_setup.py

# Create sample data
python populate_sample_data.py
```

### Background Tasks
```bash
# Start Celery worker
celery -A config worker -l info

# Start Celery beat (for scheduled tasks)
celery -A config beat -l info
```

## 🚀 Deployment

### Production Setup
1. Set `DEBUG=False` in environment
2. Configure production database
3. Set up Redis for caching
4. Configure email settings
5. Set up file storage (AWS S3 recommended)
6. Configure reverse proxy (Nginx)
7. Set up SSL certificates

### Docker Deployment
```bash
docker-compose up -d
```

### Environment-Specific Settings
- `development.py`: Development settings
- `production.py`: Production settings  
- `testing.py`: Test settings

## 📚 API Documentation

### Authentication
- JWT-based authentication
- Session-based web authentication
- API key support for integrations

### Endpoints
- `/api/expenses/`: Expense management
- `/api/categories/`: Category management
- `/api/splits/`: Expense splitting
- `/api/analytics/`: Analytics data
- `/api/ocr/`: Receipt processing
- `/api/ai/`: AI-powered features

## 🔒 Security

### Features
- Input validation and sanitization
- CSRF protection
- XSS prevention
- SQL injection prevention (using ODM)
- Rate limiting
- Session management
- File upload security
- API authentication

### Best Practices
- Regular security updates
- Secure configuration
- Error handling
- Logging and monitoring
- Data encryption
- Access control

## 🌐 Internationalization

### Supported Languages
- English (default)
- Hindi (planned)

### Localization Features
- Indian currency format (₹)
- Indian date format (DD/MM/YYYY)
- Regional merchant recognition
- Local tax considerations

## 📱 Mobile Support

### Features
- Responsive design
- Touch-friendly interface
- Mobile-optimized forms
- Offline capability (planned)
- Push notifications (planned)
- Camera integration for receipts

## 🤝 Contributing

### Getting Started
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

### Code Style
- Follow PEP 8 for Python
- Use meaningful variable names
- Add docstrings to functions
- Write comprehensive tests

### Issues
- Bug reports
- Feature requests
- Documentation improvements
- Performance optimizations

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Support

### Documentation
- API documentation: `/docs/api.md`
- Deployment guide: `/docs/deployment.md`
- User guide: `/docs/user_guide.md`

### Community
- GitHub Issues: Bug reports and feature requests
- Discussions: Community support and ideas
- Wiki: Additional documentation

### Commercial Support
For commercial support, custom development, or enterprise deployment, please contact us.

## 🚀 Roadmap

### Phase 1 (Current)
- ✅ Core expense management
- ✅ User authentication
- ✅ Basic analytics
- 🔄 AI integration
- 🔄 Expense splitting

### Phase 2 (Next)
- [ ] Mobile app (Flutter)
- [ ] Advanced AI features
- [ ] Multi-currency support
- [ ] Bank integration
- [ ] Advanced reporting

### Phase 3 (Future)
- [ ] Business expense management
- [ ] Team collaboration
- [ ] API marketplace
- [ ] White-label solutions
- [ ] Enterprise features

## 🙏 Acknowledgments

- Django community for the excellent framework
- MongoDB team for the flexible database
- OpenAI for AI capabilities
- Bootstrap team for the UI framework
- Chart.js for data visualization
- All contributors and users

---

**Smart Expense Manager** - Making personal finance management intelligent and effortless! 💰✨