from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AccountLockouts(BaseModel):
    id: int
    user_id: int
    locked_at: str
    locked_until: str
    reason: Optional[str]=None
    is_active: int


class ReadAccountLockouts(BaseModel):
    id: int
    user_id: int
    locked_at: str
    locked_until: str
    reason: Optional[str]=None
    is_active: int
    class Config:
        from_attributes = True


class AppUserAnalytics(BaseModel):
    id: int
    session_id: str
    action: str
    version: Optional[str]=None
    timestamp: Any
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: Any


class ReadAppUserAnalytics(BaseModel):
    id: int
    session_id: str
    action: str
    version: Optional[str]=None
    timestamp: Any
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: Any
    class Config:
        from_attributes = True


class LoginAttempts(BaseModel):
    id: int
    user_id: Optional[Union[int, float]]=None
    email: str
    success: int
    ip_address: Optional[str]=None
    attempted_at: str


class ReadLoginAttempts(BaseModel):
    id: int
    user_id: Optional[Union[int, float]]=None
    email: str
    success: int
    ip_address: Optional[str]=None
    attempted_at: str
    class Config:
        from_attributes = True


class PasswordResets(BaseModel):
    id: int
    user_id: int
    token: str
    expires_at_dt: str
    created_at_dt: str


class ReadPasswordResets(BaseModel):
    id: int
    user_id: int
    token: str
    expires_at_dt: str
    created_at_dt: str
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    id: int
    user_id: int
    token: str
    remember_me: int
    expires_at_dt: str
    created_at_dt: str


class ReadSessions(BaseModel):
    id: int
    user_id: int
    token: str
    remember_me: int
    expires_at_dt: str
    created_at_dt: str
    class Config:
        from_attributes = True


class Users(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None


class ReadUsers(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None
    class Config:
        from_attributes = True




class PostPasswordResets(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    token: str = Field(..., max_length=100)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutPasswordResetsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    token: str = Field(..., max_length=100)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAppUserAnalytics(BaseModel):
    id: Union[int, float] = Field(...)
    session_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    version: Optional[str]=None
    timestamp: str = Field(..., max_length=100)
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutAppUserAnalyticsId(BaseModel):
    id: Union[int, float] = Field(...)
    session_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    version: Optional[str]=None
    timestamp: str = Field(..., max_length=100)
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAccountLockouts(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    locked_at: str = Field(..., max_length=100)
    locked_until: str = Field(..., max_length=100)
    reason: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutAccountLockoutsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    locked_at: str = Field(..., max_length=100)
    locked_until: str = Field(..., max_length=100)
    reason: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    token: str = Field(..., max_length=100)
    remember_me: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    token: str = Field(..., max_length=100)
    remember_me: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostLoginAttempts(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    email: str = Field(..., max_length=255)
    success: Union[int, float] = Field(...)
    ip_address: Optional[str]=None
    attempted_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutLoginAttemptsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    email: str = Field(..., max_length=255)
    success: Union[int, float] = Field(...)
    ip_address: Optional[str]=None
    attempted_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPasswordResetsIdQueryParams(BaseModel):
    """Query parameter validation for get_password_resets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppUserAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_user_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAccountLockoutsIdQueryParams(BaseModel):
    """Query parameter validation for get_account_lockouts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAccountLockoutsIdQueryParams(BaseModel):
    """Query parameter validation for delete_account_lockouts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppUserAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_user_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLoginAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_login_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLoginAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_login_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePasswordResetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_password_resets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
