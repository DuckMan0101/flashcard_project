import json
import os
from pypdf import PdfReader
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from groq import Groq
from .models import FlashcardSet, Flashcard

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 1. SIGNUP VIEW
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Register hote hi auto-login kar do
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'cards/signup.html', {'form': form})

# 2. LOGIN VIEW
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'cards/login.html', {'form': form})

# 3. LOGOUT VIEW
def logout_view(request):
    logout(request)
    return redirect('login')

# 4. DASHBOARD VIEW: Yahan user ke saare purane decks dikhenge
@login_required(login_url='login')
def dashboard(request):
    # Bas isi logged-in user ke decks data lekar aao
    user_decks = FlashcardSet.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'cards/dashboard.html', {'decks': user_decks})

# 5. GENERATE FLASHCARD VIEW (UPDATED WITH LOGIN)


@login_required(login_url='login')
def index(request):
    if request.method == 'POST':
        title = request.POST.get('title', 'Untitled Deck')
        user_text = request.POST.get('user_text', '')
        pdf_file = request.FILES.get('pdf_file') # <-- PDF file catch ki

        final_text = ""

        # CASE 1: Agar user ne PDF file upload ki hai
        if pdf_file:
            try:
                reader = PdfReader(pdf_file)
                # Saare pages se text read karke ek string mein jod rahe hain
                for page in reader.pages:
                    extracted_text = page.extract_text()
                    if extracted_text:
                        final_text += extracted_text + "\n"
            except Exception as e:
                return render(request, 'cards/index.html', {'error': 'PDF padhne mein koi dikkat aayi.'})
        
        # CASE 2: Agar PDF nahi hai, toh normal pasted text use karo
        else:
            final_text = user_text

        # Agar dono jagah se koi text mila, toh AI ko bhejo
        if final_text.strip():
            # Tokens overflow se bachne ke liye text ko limit kar dete hain (e.g., first 15000 characters)
            final_text = final_text[:15000]

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                response_format={ "type": "json_object" },
                messages=[
                    {"role": "system", "content": "You are an assistant that creates educational flashcards. Output a strict JSON object with a single key 'flashcards', containing an array of objects. Each object must have 'front' (the question) and 'back' (the short answer)."},
                    {"role": "user", "content": f"Create flashcards from this text:\n\n{final_text}"}
                ]
            )

            ai_response_text = response.choices[0].message.content
            data = json.loads(ai_response_text)

            deck = FlashcardSet.objects.create(title=title, user=request.user)

            for card in data.get('flashcards', []):
                Flashcard.objects.create(
                    card_set=deck,
                    front=card.get('front'),
                    back=card.get('back')
                )

            return redirect('deck_detail', deck_id=deck.id)

    return render(request, 'cards/index.html')



            

           

# 6. DETAIL VIEW (UPDATED FOR SECURITY)
@login_required(login_url='login')
def deck_detail(request, deck_id):
    # Security: Koi doosra user kisi aur ka deck na dekh paaye
    deck = get_object_or_404(FlashcardSet, id=deck_id, user=request.user)
    cards = deck.cards.all()
    return render(request, 'cards/detail.html', {'deck': deck, 'cards': cards})
