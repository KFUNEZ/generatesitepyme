class GenerateRequest:
    def __init__(
        self,
        companyDescription: str = "",
        websiteCreationRequestId: str = "",
        imagesName: list = None,
        companyOwner: str = "",
        companyPrimaryColor: str = "",
        companyName: str = "",
        companyAccentColor: str = "",
        contact: list = None,
        imagesData: list = None
    ):
        self.companyDescription = companyDescription
        self.websiteCreationRequestId = websiteCreationRequestId
        self.imagesName = imagesName if imagesName is not None else []
        self.companyOwner = companyOwner
        self.companyPrimaryColor = companyPrimaryColor
        self.companyName = companyName
        self.companyAccentColor = companyAccentColor
        self.contact = contact if contact is not None else []
        self.imagesData = imagesData if imagesData is not None else []

    def to_dict(self):
        return {
            "companyDescription": self.companyDescription,
            "websiteCreationRequestId": self.websiteCreationRequestId,
            "images": self.imagesName,
            "companyOwner": self.companyOwner,
            "companyPrimaryColor": self.companyPrimaryColor,
            "companyName": self.companyName,
            "companyAccentColor": self.companyAccentColor,
            "contact": self.contact,
            "imagesData": self.imagesData
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            companyDescription=data.get("CompanyDescription", ""),
            websiteCreationRequestId=data.get("WebsiteCreationRequestId", ""),
            imagesName=data.get("Images", []),
            companyOwner=data.get("CompanyOwner", ""),
            companyPrimaryColor=data.get("CompanyPrimaryColor", ""),
            companyName=data.get("CompanyName", ""),
            companyAccentColor=data.get("CompanyAccentColor", ""),
            contact=data.get("Contact", []),
            imagesData=data.get("ImagesData", [])
        )