from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class UserManagementBlockingTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin',
            password='adminpass',
            is_staff=True,
            is_superuser=True,
            email='admin@example.com',
        )
        self.regular = User.objects.create_user(
            username='regular',
            password='regularpass',
            email='regular@example.com',
        )

    def test_admin_can_block_regular_user(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse('user_management'),
            {'user_id': self.regular.id, 'action': 'block'}
        )

        self.assertRedirects(response, reverse('user_management'))
        self.regular.refresh_from_db()
        self.assertFalse(self.regular.is_active)

    def test_admin_can_unblock_regular_user(self):
        self.regular.is_active = False
        self.regular.save(update_fields=['is_active'])

        self.client.force_login(self.admin)
        response = self.client.post(
            reverse('user_management'),
            {'user_id': self.regular.id, 'action': 'unblock'}
        )

        self.assertRedirects(response, reverse('user_management'))
        self.regular.refresh_from_db()
        self.assertTrue(self.regular.is_active)

    def test_user_management_cannot_modify_admin_accounts(self):
        other_admin = User.objects.create_user(
            username='otheradmin',
            password='otherpass',
            is_staff=True,
            email='otheradmin@example.com',
        )

        self.client.force_login(self.admin)
        response = self.client.post(
            reverse('user_management'),
            {'user_id': other_admin.id, 'action': 'block'}
        )

        self.assertRedirects(response, reverse('user_management'))
        other_admin.refresh_from_db()
        self.assertTrue(other_admin.is_active)


class LoginViewBlockedUserTests(TestCase):
    def setUp(self):
        self.blocked_user = User.objects.create_user(
            username='blocked_user',
            password='blockedpass',
            email='blocked@example.com',
            is_active=False,
        )

    def test_blocked_user_sees_error_message_on_login(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'blocked_user', 'password': 'blockedpass'},
            follow=True
        )

        self.assertContains(response, "Your account is blocked by admin.")
