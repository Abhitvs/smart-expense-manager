"""
Views for AI engine app.
"""

from datetime import datetime, timedelta
from decimal import Decimal

from django.shortcuts import render
from django.views.generic import TemplateView

from apps.expenses.models import Expense, Budget
from apps.accounts.models import UserProfile


class ProcessReceiptView(TemplateView):
    template_name = 'ai_engine/process_receipt.html'


class OCRResultView(TemplateView):
    template_name = 'ai_engine/ocr_result.html'


class CategorizationView(TemplateView):
    template_name = 'ai_engine/categorization.html'


class CategorizationFeedbackView(TemplateView):
    template_name = 'ai_engine/categorization_feedback.html'


class InsightsView(TemplateView):
    template_name = 'ai_engine/insights.html'

    def get_user_profile(self, request_user):
        if hasattr(request_user, 'mongo_user'):
            return request_user.mongo_user
        return UserProfile.objects(username=request_user.username).first()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_profile = self.get_user_profile(self.request.user)
        if not user_profile:
            return context

        today = datetime.utcnow().date()
        start_30 = today - timedelta(days=30)
        start_7 = today - timedelta(days=7)
        prev_7_start = today - timedelta(days=14)

        # Pull expenses
        last_30 = Expense.objects(user=user_profile, date__gte=start_30).order_by('date')
        last_7 = [e for e in last_30 if e.date.date() >= start_7]
        prev_7 = [e for e in last_30 if prev_7_start <= e.date.date() < start_7]

        total_30 = float(sum(e.amount for e in last_30)) if last_30 else 0.0
        avg_daily_30 = round(total_30 / 30.0, 2)

        total_7 = float(sum(e.amount for e in last_7)) if last_7 else 0.0
        total_prev_7 = float(sum(e.amount for e in prev_7)) if prev_7 else 0.0
        velocity = None
        if total_prev_7 > 0:
            velocity = round(((total_7 - total_prev_7) / total_prev_7) * 100.0, 1)

        # Top categories (last 30)
        category_totals = {}
        for e in last_30:
            if e.category:
                name = e.category.name
                category_totals[name] = category_totals.get(name, 0.0) + float(e.amount)
        top_categories = sorted(
            [{'name': k, 'amount': v} for k, v in category_totals.items()],
            key=lambda x: x['amount'], reverse=True
        )[:3]

        # Budget status for current month
        budgets = Budget.objects(user=user_profile, month=today.month, year=today.year)
        budget_alerts = []
        for b in budgets:
            spent = float(b.current_spent)
            limit = float(b.monthly_limit)
            if limit > 0:
                pct = (spent / limit) * 100.0
                if pct >= 100:
                    budget_alerts.append({
                        'category': b.category.name,
                        'status': 'exceeded',
                        'over_by': round(spent - limit, 2)
                    })
                elif pct >= (b.alert_threshold * 100.0):
                    budget_alerts.append({
                        'category': b.category.name,
                        'status': 'near',
                        'percent': round(pct, 1)
                    })

        # Suggestions
        suggestions = []
        if top_categories:
            top = top_categories[0]
            suggestions.append(f"You're spending the most on {top['name']} in the last 30 days. Consider setting a tighter budget or looking for savings in this category.")
        if velocity is not None:
            if velocity > 0:
                suggestions.append(f"Your spending increased by {velocity}% compared to the previous week. Try a weekly spending cap to slow the growth.")
            elif velocity < 0:
                suggestions.append(f"Great job! Your spending decreased by {abs(velocity)}% compared to the previous week. Keep it up.")
        for alert in budget_alerts:
            if alert['status'] == 'exceeded':
                suggestions.append(f"Budget exceeded for {alert['category']}. You're over by ₹{alert['over_by']:.2f}. Reduce spending or adjust the limit.")
            elif alert['status'] == 'near':
                suggestions.append(f"You're at {alert['percent']}% of your {alert['category']} budget.")

        context.update({
            'stats': {
                'total_30': total_30,
                'avg_daily_30': avg_daily_30,
                'total_7': total_7,
                'velocity': velocity,
                'top_categories': top_categories,
            },
            'insights_budget_alerts': budget_alerts,
            'suggestions': suggestions,
        })
        return context


class SpendingPatternsView(TemplateView):
    template_name = 'ai_engine/spending_patterns.html'


class BudgetPredictionsView(TemplateView):
    template_name = 'ai_engine/budget_predictions.html'