#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support System Configuration
إعدادات نظام الدعم الفني
"""

import os
from datetime import timedelta

class SupportConfig:
    """إعدادات نظام الدعم الفني"""
    
    # إعدادات التذاكر
    TICKET_SETTINGS = {
        'auto_assign': True,  # تعيين تلقائي للتذاكر
        'auto_close_days': 7,  # إغلاق تلقائي بعد 7 أيام من الحل
        'escalation_hours': {
            'critical': 4,
            'high': 8,
            'medium': 24,
            'low': 72
        },
        'default_priority': 'medium',
        'categories': [
            'hardware',
            'software', 
            'network',
            'access',
            'email',
            'printer',
            'phone',
            'other'
        ],
        'statuses': [
            'open',
            'in_progress',
            'pending',
            'resolved',
            'closed'
        ]
    }
    
    # إعدادات المساعدة عن بُعد
    REMOTE_ASSISTANCE = {
        'enabled': True,
        'session_timeout': 3600,  # ساعة واحدة
        'max_concurrent_sessions': 10,
        'allowed_session_types': [
            'screen_share',
            'remote_control',
            'file_transfer'
        ],
        'connection_code_length': 8,
        'require_approval': True,
        'log_sessions': True
    }
    
    # إعدادات مراقبة الأنظمة
    SYSTEM_MONITORING = {
        'enabled': True,
        'check_interval': 300,  # 5 دقائق
        'timeout': 30,  # 30 ثانية
        'retry_attempts': 3,
        'alert_thresholds': {
            'cpu_usage': 90,
            'memory_usage': 85,
            'disk_usage': 90,
            'response_time': 5000  # 5 ثوان
        },
        'monitored_services': [
            'http',
            'https',
            'ssh',
            'rdp',
            'ping'
        ]
    }
    
    # إعدادات قاعدة المعرفة
    KNOWLEDGE_BASE = {
        'enabled': True,
        'allow_public_articles': True,
        'require_approval': False,
        'categories': [
            'hardware',
            'software',
            'network',
            'security',
            'email',
            'printer',
            'phone',
            'general'
        ],
        'max_article_size': 50000,  # 50KB
        'allow_attachments': True,
        'max_attachment_size': 10485760,  # 10MB
        'allowed_file_types': [
            'pdf', 'doc', 'docx', 'txt',
            'jpg', 'jpeg', 'png', 'gif',
            'zip', 'rar'
        ]
    }
    
    # إعدادات الإشعارات
    NOTIFICATIONS = {
        'enabled': True,
        'email_notifications': True,
        'sms_notifications': False,
        'push_notifications': True,
        'notification_types': {
            'ticket_created': {
                'enabled': True,
                'recipients': ['assigned_technician', 'supervisor'],
                'template': 'ticket_created'
            },
            'ticket_updated': {
                'enabled': True,
                'recipients': ['requester', 'assigned_technician'],
                'template': 'ticket_updated'
            },
            'ticket_assigned': {
                'enabled': True,
                'recipients': ['assigned_technician'],
                'template': 'ticket_assigned'
            },
            'system_down': {
                'enabled': True,
                'recipients': ['all_technicians', 'supervisor'],
                'template': 'system_alert'
            },
            'security_alert': {
                'enabled': True,
                'recipients': ['security_team', 'supervisor'],
                'template': 'security_alert'
            }
        }
    }
    
    # إعدادات الأمان
    SECURITY_SETTINGS = {
        'enable_2fa': False,
        'session_timeout': 3600,  # ساعة واحدة
        'max_login_attempts': 5,
        'lockout_duration': 900,  # 15 دقيقة
        'password_policy': {
            'min_length': 8,
            'require_uppercase': True,
            'require_lowercase': True,
            'require_numbers': True,
            'require_symbols': False
        },
        'audit_log': True,
        'encrypt_sensitive_data': True
    }
    
    # إعدادات التكامل
    INTEGRATIONS = {
        'active_directory': {
            'enabled': False,
            'server': '',
            'domain': '',
            'use_ssl': True
        },
        'email_server': {
            'smtp_server': 'localhost',
            'smtp_port': 587,
            'use_tls': True,
            'username': '',
            'password': ''
        },
        'sms_gateway': {
            'enabled': False,
            'provider': '',
            'api_key': '',
            'sender_id': ''
        },
        'backup_service': {
            'enabled': True,
            'provider': 'local',
            'backup_interval': 24,  # ساعة
            'retention_days': 30
        }
    }
    
    # إعدادات الأداء
    PERFORMANCE = {
        'cache_enabled': True,
        'cache_timeout': 300,  # 5 دقائق
        'database_pool_size': 10,
        'max_concurrent_requests': 100,
        'request_timeout': 30,
        'enable_compression': True,
        'static_file_caching': True
    }
    
    # إعدادات السجلات
    LOGGING = {
        'level': 'INFO',
        'file_path': 'logs/support.log',
        'max_file_size': 10485760,  # 10MB
        'backup_count': 5,
        'log_format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        'log_requests': True,
        'log_errors': True,
        'log_security_events': True
    }

class DevelopmentSupportConfig(SupportConfig):
    """إعدادات التطوير"""
    DEBUG = True
    TESTING = False
    
    # تقليل أوقات الانتظار للتطوير
    TICKET_SETTINGS = SupportConfig.TICKET_SETTINGS.copy()
    TICKET_SETTINGS['escalation_hours'] = {
        'critical': 1,
        'high': 2,
        'medium': 4,
        'low': 8
    }
    
    SYSTEM_MONITORING = SupportConfig.SYSTEM_MONITORING.copy()
    SYSTEM_MONITORING['check_interval'] = 60  # دقيقة واحدة
    
    LOGGING = SupportConfig.LOGGING.copy()
    LOGGING['level'] = 'DEBUG'

class ProductionSupportConfig(SupportConfig):
    """إعدادات الإنتاج"""
    DEBUG = False
    TESTING = False
    
    # إعدادات أمان محسنة للإنتاج
    SECURITY_SETTINGS = SupportConfig.SECURITY_SETTINGS.copy()
    SECURITY_SETTINGS['enable_2fa'] = True
    SECURITY_SETTINGS['session_timeout'] = 1800  # 30 دقيقة
    
    # تحسين الأداء للإنتاج
    PERFORMANCE = SupportConfig.PERFORMANCE.copy()
    PERFORMANCE['cache_timeout'] = 600  # 10 دقائق
    PERFORMANCE['database_pool_size'] = 20

class TestingSupportConfig(SupportConfig):
    """إعدادات الاختبار"""
    DEBUG = True
    TESTING = True
    
    # تعطيل الإشعارات أثناء الاختبار
    NOTIFICATIONS = SupportConfig.NOTIFICATIONS.copy()
    NOTIFICATIONS['email_notifications'] = False
    NOTIFICATIONS['sms_notifications'] = False
    
    # تسريع العمليات للاختبار
    REMOTE_ASSISTANCE = SupportConfig.REMOTE_ASSISTANCE.copy()
    REMOTE_ASSISTANCE['session_timeout'] = 300  # 5 دقائق
    
    SYSTEM_MONITORING = SupportConfig.SYSTEM_MONITORING.copy()
    SYSTEM_MONITORING['check_interval'] = 30  # 30 ثانية

# تحديد التكوين بناءً على متغير البيئة
config_name = os.environ.get('SUPPORT_CONFIG', 'development')

support_config = {
    'development': DevelopmentSupportConfig,
    'production': ProductionSupportConfig,
    'testing': TestingSupportConfig,
    'default': DevelopmentSupportConfig
}

# الحصول على التكوين المناسب
SupportConfig = support_config.get(config_name, support_config['default'])

# إعدادات إضافية للتطبيق
SUPPORT_FEATURES = {
    'ticket_system': True,
    'remote_assistance': True,
    'system_monitoring': True,
    'knowledge_base': True,
    'asset_integration': True,
    'reporting': True,
    'mobile_app': False,
    'api_access': True
}

# قوالب الإشعارات
NOTIFICATION_TEMPLATES = {
    'ticket_created': {
        'subject': 'تذكرة جديدة: {ticket_number}',
        'body': '''
        تم إنشاء تذكرة جديدة:
        
        رقم التذكرة: {ticket_number}
        العنوان: {title}
        المُرسل: {requester_name}
        الأولوية: {priority}
        
        يمكنك عرض التذكرة من خلال الرابط التالي:
        {ticket_url}
        '''
    },
    'ticket_updated': {
        'subject': 'تحديث التذكرة: {ticket_number}',
        'body': '''
        تم تحديث التذكرة:
        
        رقم التذكرة: {ticket_number}
        الحالة الجديدة: {status}
        التعليق: {comment}
        
        يمكنك عرض التذكرة من خلال الرابط التالي:
        {ticket_url}
        '''
    },
    'system_alert': {
        'subject': 'تنبيه النظام: {alert_type}',
        'body': '''
        تم اكتشاف مشكلة في النظام:
        
        نوع التنبيه: {alert_type}
        النظام المتأثر: {system_name}
        الوصف: {description}
        الوقت: {timestamp}
        
        يرجى اتخاذ الإجراء المناسب فوراً.
        '''
    }
}

# إعدادات قاعدة البيانات للدعم الفني
SUPPORT_DATABASE_TABLES = [
    'support_tickets',
    'support_comments', 
    'support_attachments',
    'remote_sessions',
    'system_monitoring',
    'knowledge_articles',
    'security_alerts',
    'support_notifications'
]

# إعدادات API
API_SETTINGS = {
    'version': 'v1',
    'rate_limiting': {
        'enabled': True,
        'requests_per_minute': 60,
        'requests_per_hour': 1000
    },
    'authentication': {
        'method': 'token',
        'token_expiry': 3600  # ساعة واحدة
    },
    'endpoints': {
        'tickets': True,
        'monitoring': True,
        'knowledge_base': True,
        'notifications': True
    }
}