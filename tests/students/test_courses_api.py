from http.client import responses

import pytest
from model_bakery import baker
from rest_framework.test import APIClient

from students.models import Course, Student


baseUrl = 'http://127.0.0.1:8000/api/v1'

@pytest.fixture
def client():
    return APIClient()

@pytest.fixture
def course_factory():
    def factory(*args, **kwargs):
        return baker.make(Course, *args, **kwargs)
    return factory

@pytest.fixture
def student_factory():
    def factory(*args, **kwargs):
        return baker.make(Student, *args, **kwargs)
    return factory

@pytest.mark.django_db
def test_course_retrieve(client, course_factory):
    course = course_factory()
    response = client.get(baseUrl + '/courses/'+ str(course.id) + '/')
    assert response.status_code == 200
    assert response.json()['id'] == course.id


@pytest.mark.django_db
def test_courses_list(client, course_factory):
    courses = course_factory(_quantity=5)
    response = client.get(baseUrl + '/courses/')
    assert response.status_code == 200
    data = response.json()
    for i, course in enumerate(data):
        assert course['name'] == courses[i].name


@pytest.mark.django_db
def test_filter_id(client, course_factory):
    courses = course_factory(_quantity=5)
    response = client.get(baseUrl + '/courses/'+str(courses[1].id)+'/')
    assert response.status_code == 200
    assert courses[1].name == response.json()['name']

@pytest.mark.django_db
def test_filter_name(client, course_factory):
    course = course_factory()
    response = client.get(baseUrl + '/courses/?name=' + course.name)
    assert response.status_code == 200
    assert response.json()[0]['id'] == course.id

@pytest.mark.django_db
def test_create_course_json(client, name='default'):
    response = client.post(baseUrl + '/courses/', data={'name':name})
    assert response.status_code == 201

@pytest.mark.django_db
def test_patch_course_json(client, course_factory, name='test_name'):
    course = course_factory()
    response = client.patch(baseUrl+'/courses/' + str(course.id) + '/', data={'name':name})
    assert response.status_code == 200
    course.refresh_from_db()
    assert course.name == name

@pytest.mark.django_db
def test_delete_course(client, course_factory):
    course = course_factory()
    response = client.delete(baseUrl+'/courses/' + str(course.id) + '/')
    assert response.status_code == 204