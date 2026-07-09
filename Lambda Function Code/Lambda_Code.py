import json
import boto3
import urllib.parse
from decimal import Decimal
from datetime import datetime

# Initialize AWS clients
# Note: Lambda uses its execution IAM Role automatically, so explicit
# access keys are NOT needed here (unlike local scripts).
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

# DynamoDB table name
TABLE_NAME = "youtube-table-DB"
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Triggered automatically when a new JSON file is uploaded to S3.
    Reads the YouTube trending data, transforms it, and loads it into DynamoDB.
    """

    try:
        # Step 1: Get bucket name and file key from the S3 event
        record = event['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        object_key = urllib.parse.unquote_plus(record['s3']['object']['key'])

        print(f"New file detected: s3://{bucket_name}/{object_key}")

        # Step 2: Read the JSON file from S3
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        raw_data = response['Body'].read().decode('utf-8')
        data = json.loads(raw_data)

        # Step 3: Extract video items (YouTube Data API v3 structure)
        items = data.get('items', [])

        if not items:
            print("No items found in the JSON file.")
            return {
                'statusCode': 200,
                'body': json.dumps('No items to process.')
            }

        # Step 4: Process each video and insert into DynamoDB
        success_count = 0
        error_count = 0

        for item in items:
            try:
                video_id = item.get('id', 'unknown_id')
                snippet = item.get('snippet', {})
                statistics = item.get('statistics', {})

                video_title = snippet.get('title', 'No Title')
                channel_title = snippet.get('channelTitle', 'Unknown Channel')
                published_at = snippet.get('publishedAt', '')
                category_id = snippet.get('categoryId', '0')

                # Convert numeric strings to Decimal for DynamoDB compatibility
                view_count = Decimal(statistics.get('viewCount', '0'))
                like_count = Decimal(statistics.get('likeCount', '0'))
                comment_count = Decimal(statistics.get('commentCount', '0'))

                # Timestamp for when this record was ingested
                ingestion_time = datetime.utcnow().isoformat()

                # Build the DynamoDB item
                db_item = {
                    'VideoID': video_id,                # Partition Key
                    'Title': video_title,
                    'ChannelTitle': channel_title,
                    'PublishedAt': published_at,
                    'CategoryID': category_id,
                    'ViewCount': view_count,
                    'LikeCount': like_count,
                    'CommentCount': comment_count,
                    'IngestionTime': ingestion_time,     # Sort Key (optional)
                    'SourceFile': object_key
                }

                # Step 5: Write item into DynamoDB
                table.put_item(Item=db_item)
                success_count += 1

            except Exception as item_error:
                error_count += 1
                print(f"Error processing item {item.get('id', 'unknown')}: {str(item_error)}")

        print(f"Processing complete. Success: {success_count}, Errors: {error_count}")

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Data loaded into DynamoDB successfully.',
                'success_count': success_count,
                'error_count': error_count
            })
        }

    except Exception as e:
        print(f"Lambda execution failed: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }