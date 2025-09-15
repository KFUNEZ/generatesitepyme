class GenerateRequest:
    def __init__(
        self,
        company_id: str = "",
        company_name: str = "",
        company_description: str = "",
        company_short_description: str = "",
        company_email: str = "",
        company_bucket: str = "",
        company_phone: str = "",
        company_address: str = "",
        company_primary_color: str = "",
        company_secondary_color: str = "",
        company_prompt: str = "",
        company_socials: str = "",
        company_status: str = "",
        created_at: str = "",
        images_name: list = [],
        contact: list = [],
        images_data: list = []
    ):
        self.company_name = company_name
        self.company_id = company_id
        self.company_bucket = company_bucket
        self.company_description = company_description 
        self.company_short_description = company_short_description 
        self.company_email = company_email 
        self.company_phone = company_phone 
        self.company_address = company_address 
        self.company_status = company_status
        self.company_primary_color = company_primary_color 
        self.company_secondary_color = company_secondary_color 
        self.company_prompt = company_prompt 
        self.company_socials = company_socials 
        self.created_at = created_at 
        self.images_name = images_name if images_name is not None else []
        self.contact = contact if contact is not None else []
        self.images_data = images_data if images_data is not None else []

    def to_dict(self):
        return {
            "company_name": self.company_name,
            "company_id": self.company_id,
            "company_bucket": self.company_bucket,
            "company_description": self.company_description,
            "company_short_description": self.company_short_description,
            "company_status": self.company_status,
            "company_email": self.company_email,
            "company_phone": self.company_phone,
            "company_address": self.company_address,
            "company_primary_color": self.company_primary_color,
            "company_secondary_color": self.company_secondary_color,            
            "company_socials": self.company_socials,
            "created_at": self.created_at,
            "imagesName": self.images_name,
            "imagesData": self.images_data
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(            
            company_id=data.get("company_id", ""),
            company_name=data.get("company_name", ""),
            company_bucket=data.get("company_bucket", ""),
            company_description=data.get("company_description", ""),
            company_email=data.get("company_email", ""),
            company_status=data.get("company_status", ""),
            company_phone=data.get("company_phone", ""),
            company_address=data.get("company_address", ""),
            company_primary_color=data.get("company_primary_color", ""),
            company_secondary_color=data.get("company_secondary_color", ""),
            company_short_description=data.get("company_short_description", ""),
            company_socials=data.get("company_socials", ""),
            created_at=data.get("created_at", ""),
            images_name=data.get("imagesName", []),            
            images_data=data.get("imagesData", [])
        )