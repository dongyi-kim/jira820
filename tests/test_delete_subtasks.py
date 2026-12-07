"""Jira requires explicit consent before deleting an issue's Sub-tasks."""


def family(client, pk):
    def create(fields):
        response = client.post('/rest/api/2/issue', json={'fields': {
            'project': {'key': pk}, 'summary': 'delete contract', **fields}})
        assert response.status_code == 201
        return response.json()['key']
    parent = create({'issuetype': {'name': 'Task'}})
    child = create({'issuetype': {'name': 'Sub-task'}, 'parent': {'key': parent}})
    return parent, child


def test_parent_delete_requires_explicit_subtask_flag(client, pk):
    parent, child = family(client, pk)
    for suffix in ('', '?deleteSubtasks=false'):
        assert client.delete('/rest/api/2/issue/' + parent + suffix).status_code == 400
        assert client.get('/rest/api/2/issue/' + parent).status_code == 200
        assert client.get('/rest/api/2/issue/' + child).status_code == 200
    assert client.delete('/rest/api/2/issue/' + parent + '?deleteSubtasks=true').status_code == 204
    assert client.get('/rest/api/2/issue/' + parent).status_code == 404
    assert client.get('/rest/api/2/issue/' + child).status_code == 404


def test_deleting_a_subtask_removes_its_parent_membership(client, pk):
    parent, child = family(client, pk)
    assert client.delete('/rest/api/2/issue/' + child).status_code == 204
    response = client.get('/rest/api/2/issue/' + parent)
    assert response.status_code == 200
    assert response.json()['fields']['subtasks'] == []
    assert client.delete('/rest/api/2/issue/' + parent).status_code == 204
