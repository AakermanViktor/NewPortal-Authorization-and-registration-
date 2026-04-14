from django import forms
from .models import Post
from allauth.account.forms import SignupForm
from django.contrib.auth.models import Group

class PostForm(forms.ModelForm):
   class Meta:
       model = Post
       fields = ['title', 'content']
       widgets = {
           'title': forms.TextInput(attrs={'class': 'form-control', 'size': 80}),
           'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
       }


class BasicSignupForm(SignupForm):

    def save(self, request):

        user = super().save(request)

        common_group, created = Group.objects.get_or_create(name='common')
        user.groups.add(common_group)

        return user