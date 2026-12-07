"""Create metadata advertises supported fields for a faithful clone/create client."""


def test_create_metadata_exposes_main_fields_and_type_specific_parent(client, app):
    store = app.state.store
    response = client.get('/rest/api/2/issue/createmeta')
    assert response.status_code == 200
    types = {row['name']: row['fields'] for row in response.json()['projects'][0]['issuetypes']}
    for fields in types.values():
        assert {'project', 'summary', 'issuetype', 'description', 'priority', 'components',
                'assignee', 'labels', 'duedate', store.config.sp_field} <= fields.keys()
    assert 'parent' in types['Sub-task']
    assert 'parent' not in types['Task']
    assert store.config.epic_link_field in types['Task']
    assert store.config.epic_name_field in types['Epic']


def test_create_metadata_resolves_an_injected_project(client, app):
    from copy import deepcopy
    store = app.state.store
    row = deepcopy(next(iter(store.issues.values())))
    row.update(key='OTHER-1', project='OTHER')
    store.issues[row['key']] = row
    response = client.get('/rest/api/2/issue/createmeta', params={'projectKeys': 'OTHER'})
    assert response.status_code == 200
    assert [project['key'] for project in response.json()['projects']] == ['OTHER']
    assert response.json()['projects'][0]['issuetypes']
