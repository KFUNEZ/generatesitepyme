class GenerateRequest:
    def __init__(self, companyName: str = "", companyDescription: str = "", companyPrimaryColor: str = "", companyAccentColor: str = ""):
        self.companyName = companyName
        self.companyDescription = companyDescription
        self.companyPrimaryColor = companyPrimaryColor
        self.companyAccentColor = companyAccentColor
    def to_dict(self):
        return {
            "companyName": self.companyName,
            "companyDescription": self.companyDescription,
            "companyPrimaryColor": self.companyPrimaryColor,
            "companyAccentColor": self.companyAccentColor
        }