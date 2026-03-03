from django.apps import AppConfig

class DsaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.dsa'
    verbose_name = 'DSA Learning'
    
    def ready(self):
        # Load signals
        import apps.dsa.signals