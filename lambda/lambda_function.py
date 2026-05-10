import json
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('clf-c02-exam-results')

def lambda_handler(event, context):
    if event.get('requestContext', {}).get('http', {}).get('method') == 'OPTIONS':
        return cors_response(200, 'OK')
    
    try:
        body = json.loads(event.get('body', '{}'))
        
        # Always override timestamps with server-side UTC time
        now = datetime.now(timezone.utc).isoformat()
        body['examEndTime'] = now
        body['examStartTime'] = now
        body['date'] = now.split('T')[0]

        table.put_item(Item=body)
        return cors_response(200, {'message': 'Saved successfully'})
    except Exception as e:
        return cors_response(500, {'error': str(e)})

def cors_response(status, body):
    return {
        'statusCode': status,
        'headers': {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'POST, OPTIONS'
        },
        'body': json.dumps(body)
    }
