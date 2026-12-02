import os
from django import forms
from .models import Activity, Announcement, Club, Document, Membership, Profile


class ClubForm(forms.ModelForm):
    class Meta:
        model = Club
        fields = ['name', 'category', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Robotics Club'}),
            'category': forms.TextInput(attrs={'placeholder': 'e.g. Technical, Cultural, Sports'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe the club...'}),
            'image': forms.TextInput(attrs={'placeholder': 'Optional static path e.g. images/coding.png'}),
        }


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = ['club', 'title', 'description', 'date', 'venue', 'capacity']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'capacity': forms.NumberInput(attrs={'min': 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        if capacity is not None and capacity <= 0:
            raise forms.ValidationError('Capacity must be greater than zero.')
        return capacity


class MembershipForm(forms.ModelForm):
    class Meta:
        model = Membership
        fields = ['club', 'reason', 'agreed_to_rules']
        widgets = {
            'reason': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Tell us about your interests and reasons for joining...',
                }
            ),
        }

    def clean_reason(self):
        reason = self.cleaned_data.get('reason', '').strip()
        if not reason:
            raise forms.ValidationError('Please provide a reason for joining.')
        return reason

    def clean_agreed_to_rules(self):
        agreed = self.cleaned_data.get('agreed_to_rules')
        if not agreed:
            raise forms.ValidationError('You must agree to follow the club rules and guidelines.')
        return agreed


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['club', 'title', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5}),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if not title:
            raise forms.ValidationError('Announcement title cannot be blank.')
        return title

    def clean_message(self):
        message = self.cleaned_data.get('message', '').strip()
        if not message:
            raise forms.ValidationError('Announcement message cannot be blank.')
        return message


class DocumentForm(forms.ModelForm):
    ALLOWED_EXTENSIONS = {
        '.pdf', '.doc', '.docx', '.ppt', '.pptx',
        '.xls', '.xlsx', '.jpg', '.jpeg', '.png',
    }
    MAX_SIZE = 10 * 1024 * 1024  # 10 MB

    class Meta:
        model = Document
        fields = ['title', 'file']

    def clean_file(self):
        uploaded_file = self.cleaned_data.get('file')
        if not uploaded_file:
            raise forms.ValidationError('Please select a file to upload.')
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise forms.ValidationError('Invalid file format.')
        if uploaded_file.size > self.MAX_SIZE:
            raise forms.ValidationError('File size must not exceed 10 MB.')
        return uploaded_file


class ProfileImageForm(forms.ModelForm):
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    MAX_SIZE = 5 * 1024 * 1024  # 5 MB

    class Meta:
        model = Profile
        fields = ['image']

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if not image:
            raise forms.ValidationError('Please select an image to upload.')
        ext = os.path.splitext(image.name)[1].lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise forms.ValidationError('Unsupported image format. Use JPG, PNG, GIF, or WEBP.')
        if image.size > self.MAX_SIZE:
            raise forms.ValidationError('Profile image must not exceed 5 MB.')
        return image
