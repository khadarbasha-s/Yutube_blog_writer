from django.test import TestCase, Client
from django.urls import reverse
import json

class APITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.search_url = reverse('api:search')

    def test_search_endpoint_returns_200(self):
        """Test that the search endpoint returns a 200 status code"""
        data = {'query': 'test query'}
        response = self.client.post(
            self.search_url,
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

    def test_search_requires_query_parameter(self):
        """Test that the search endpoint requires a query parameter"""
        response = self.client.post(
            self.search_url,
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())

    def test_search_returns_expected_structure(self):
        """Test that the search endpoint returns the expected response structure"""
        data = {'query': 'test'}
        response = self.client.post(
            self.search_url,
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('result', response_data)
        self.assertIn('audio_url', response_data)
        self.assertIn('sources', response_data)
