from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieJWTAuthentication(JWTAuthentication):
    def get_raw_token(self, header):
        # ignore header; read from cookie first
        token = self.request.COOKIES.get("access_token")
        return token or super().get_raw_token(header)
