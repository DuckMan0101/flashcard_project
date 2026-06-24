from django.db import models
from django.contrib.auth.models import User # <-- Django ka built-in User model 

class FlashcardSet(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='decks', null=True, blank=True)
    title = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Flashcard(models.Model):
    card_set = models.ForeignKey(FlashcardSet, on_delete=models.CASCADE, related_name='cards')
    front = models.TextField() # Isme Question rahega
    back = models.TextField()  # Isme Answer rahega

    def __str__(self):
        return f"{self.front[:20]}..."

