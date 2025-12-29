"""
API views for ai_engine app.
"""

import pytesseract
from PIL import Image
from io import BytesIO
import google.generativeai as genai
from decimal import Decimal
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from utils.constants import EXPENSE_CATEGORIES, GEMINI_MODEL, GEMINI_MAX_TOKENS, GEMINI_TEMPERATURE
from utils.helpers import format_currency


class OCRAPIView(APIView):
    def post(self, request):
        # Check if receipt file is provided
        if 'receipt' not in request.FILES:
            return Response({'error': 'Receipt file is required'}, status=status.HTTP_400_BAD_REQUEST)

        receipt_file = request.FILES['receipt']

        # Validate file type
        allowed_types = ['image/jpeg', 'image/png', 'image/gif']
        if receipt_file.content_type not in allowed_types:
            return Response({'error': 'Invalid file type. Only images are allowed.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Extract text from image using OCR
            image = Image.open(BytesIO(receipt_file.read()))

            if image:
                extracted_text = pytesseract.image_to_string(image)
            else:
                return Response({'error': 'Could not process the receipt file'}, status=status.HTTP_400_BAD_REQUEST)

            # Use Gemini to parse the extracted text
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel(GEMINI_MODEL)

            # Create prompt for Gemini
            categories_list = [cat['name'] for cat in EXPENSE_CATEGORIES]
            prompt = f"""
            Analyze the following receipt text and extract the following information in JSON format:
            - amount: the total amount paid (as a number). If multiple amounts are present, prioritize the amount next to the word "Total" or the largest amount.
            - currency: the currency used (e.g., USD, INR, etc.). If not explicitly mentioned, assume INR.
            - category: the most appropriate expense category from this list: {', '.join(categories_list)}
            - merchant: the merchant or store name
            - date: the transaction date in YYYY-MM-DD format (if available)
            - description: a brief description of the purchase

            Receipt text:
            {extracted_text}

            Return only valid JSON with these keys. If information is not available, use null or empty string.
            """

            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=GEMINI_TEMPERATURE,
                    max_output_tokens=GEMINI_MAX_TOKENS,
                )
            )

            # Parse Gemini response
            import json
            try:
                parsed_data = json.loads(response.text.strip())
            except json.JSONDecodeError:
                return Response({'error': 'Failed to parse AI response'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            # Process the amount to ensure it's in INR
            amount = parsed_data.get('amount')
            currency = parsed_data.get('currency', 'INR').upper()

            if amount:
                amount = Decimal(str(amount))
                if currency == 'USD':
                    # Convert USD to INR (using approximate exchange rate, in production use real API)
                    exchange_rate = Decimal('83.0')  # Approximate USD to INR rate
                    amount_inr = amount * exchange_rate
                    parsed_data['original_amount'] = amount
                    parsed_data['original_currency'] = currency
                    parsed_data['exchange_rate'] = float(exchange_rate)
                    parsed_data['amount'] = float(amount_inr)
                    parsed_data['currency'] = 'INR'
                else:
                    parsed_data['amount'] = float(amount)
                    parsed_data['currency'] = currency

                # Format amount for display
                parsed_data['formatted_amount'] = format_currency(Decimal(str(parsed_data['amount'])), '₹')

            # Ensure category is valid
            category = parsed_data.get('category')
            if category and category not in [cat['name'] for cat in EXPENSE_CATEGORIES]:
                # Find closest match or default to Miscellaneous
                parsed_data['category'] = 'Miscellaneous'

            return Response(parsed_data)

        except Exception as e:
            return Response({'error': f'Processing failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
