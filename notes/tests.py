from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Note

# Create your tests here.

class NoteModleAndAuthTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(username='alice', password='password123')
        self.user2 = User.objects.create_user(username='bob', password='password123')

        # Create notes assigned to each user
        self.note1 = Note.objects.create(
            user=self.user1,
            title='Alice Note',
            url='https://alice.com',
            content='Alice content'

        )

        self.note2 = Note.objects.create(
            user=self.user2,
            title='Bob Note',
            url='https://bob.com',
            content='Bob content'
        )

    # 1. Model Test
    def test_note_creation_and_string_representation(self):
        """Test Note model fields and __str__ method."""
        self.assertEqual(str(self.note1), 'Alice Note')
        self.assertEqual(self.note1.user.username, 'alice')
        self.assertEqual(self.note1.url, 'https://alice.com')

    # 2. Access Control / Authentication Test
    def test_unauthenticated_redirect(self):
        """Unauthenticated users should be redirected to the login page."""
        response = self.client.get(reverse('note-list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)
    
    # 3. User Data Isolation Test (List View)
    def test_user_can_only_see_own_notes(self):
        """Logged-in user should only see their own notes in the list view."""
        self.client.login(username='alice', password='password123')
        response = self.client.get(reverse('note-list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alice Note')
        self.assertNotContains(response, 'Bob Note')
    
    # 4. User Data Isolation Test (Detail View Protection)
    def test_user_cannot_access_other_user_note_detail(self):
        """Alice should get a 404 error when trying to access Bob's note."""
        self.client.login(username='alice', password='password123')
        response = self.client.get(reverse('note-detail', kwargs={'pk': self.note2.pk}))

        # Queryset isolation causes a 404 for unauthorized notes
        self.assertEqual(response.status_code, 404)
    
    # 5. Note Creation Test via View
    def test_note_create_view(self):
        """Logged-in user can create a note via POST request."""
        self.client.login(username='alice', password='password123')
        response = self.client.post(reverse('note-create'), {
            'title': 'New Test Note',
            'url': 'https://test.com',
            'content': 'Test content'
        })

        self.assertEqual(response.status_code, 302) # Successful redirect
        self.assertTrue(Note.objects.filter(title='New Test Note', user=self.user1).exists())