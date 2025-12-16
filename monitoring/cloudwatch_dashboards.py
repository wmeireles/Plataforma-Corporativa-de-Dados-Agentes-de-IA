import boto3
import json
from typing import Dict, List

class DataPlatformMonitoring:
    def __init__(self):
        self.cloudwatch = boto3.client('cloudwatch')
        
    def create_data_quality_dashboard(self):
        """Dashboard para monitoramento de qualidade de dados"""
        dashboard_body = {
            "widgets": [
                {
                    "type": "metric",
                    "properties": {
                        "metrics": [
                            ["DataPlatform", "DataQualityScore", "Dataset", "finance"],
                            [".", ".", ".", "marketing"],
                            [".", ".", ".", "operations"]
                        ],
                        "period": 300,
                        "stat": "Average",
                        "region": "us-east-1",
                        "title": "Data Quality Score por Dataset"
                    }
                },
                {
                    "type": "metric",
                    "properties": {
                        "metrics": [
                            ["DataPlatform", "PipelineExecutions", "Status", "SUCCESS"],
                            [".", ".", ".", "FAILED"]
                        ],
                        "period": 300,
                        "stat": "Sum",
                        "region": "us-east-1",
                        "title": "Execuções de Pipeline"
                    }
                }
            ]
        }
        
        self.cloudwatch.put_dashboard(
            DashboardName='DataPlatform-Quality',
            DashboardBody=json.dumps(dashboard_body)
        )
    
    def setup_alerts(self):
        """Configura alertas automáticos"""
        
        self.cloudwatch.put_metric_alarm(
            AlarmName='DataQuality-Low-Score',
            ComparisonOperator='LessThanThreshold',
            EvaluationPeriods=2,
            MetricName='DataQualityScore',
            Namespace='DataPlatform',
            Period=300,
            Statistic='Average',
            Threshold=0.8,
            ActionsEnabled=True,
            AlarmActions=[
                'arn:aws:sns:us-east-1:account:data-quality-alerts'
            ],
            AlarmDescription='Alerta quando qualidade de dados está abaixo de 80%'
        )

class CustomMetrics:
    def __init__(self):
        self.cloudwatch = boto3.client('cloudwatch')
    
    def publish_data_quality_metrics(self, dataset: str, quality_scores: Dict[str, float]):
        """Publica métricas de qualidade de dados"""
        
        overall_score = sum(quality_scores.values()) / len(quality_scores)
        
        self.cloudwatch.put_metric_data(
            Namespace='DataPlatform',
            MetricData=[
                {
                    'MetricName': 'DataQualityScore',
                    'Dimensions': [
                        {
                            'Name': 'Dataset',
                            'Value': dataset
                        }
                    ],
                    'Value': overall_score,
                    'Unit': 'None'
                }
            ]
        )