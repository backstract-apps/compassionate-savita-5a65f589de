from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_password_resets(
    request: Request,
    db: Session,
):

    query = db.query(models.PasswordResets)

    password_resets_all = query.all()
    password_resets_all = (
        [new_data.to_dict() for new_data in password_resets_all]
        if password_resets_all
        else password_resets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_all": password_resets_all},
    }
    return res


async def get_password_resets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PasswordResets)
    query = query.filter(and_(models.PasswordResets.id == id))

    password_resets_one = query.first()

    password_resets_one = (
        (
            password_resets_one.to_dict()
            if hasattr(password_resets_one, "to_dict")
            else vars(password_resets_one)
        )
        if password_resets_one
        else password_resets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_one": password_resets_one},
    }
    return res


async def post_password_resets(
    request: Request,
    db: Session,
    raw_data: schemas.PostPasswordResets,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token: str = raw_data.token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "token": token,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_password_resets = models.PasswordResets(**record_to_be_added)
    db.add(new_password_resets)
    db.commit()
    db.refresh(new_password_resets)
    password_resets_inserted_record = new_password_resets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_inserted_record": password_resets_inserted_record},
    }
    return res


async def put_password_resets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPasswordResetsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token: str = raw_data.token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PasswordResets)
    query = query.filter(and_(models.PasswordResets.id == id))
    password_resets_edited_record = query.first()

    if password_resets_edited_record:
        for key, value in {
            "id": id,
            "token": token,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(password_resets_edited_record, key, value)

        db.commit()

        db.refresh(password_resets_edited_record)

        password_resets_edited_record = (
            password_resets_edited_record.to_dict()
            if hasattr(password_resets_edited_record, "to_dict")
            else vars(password_resets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_edited_record": password_resets_edited_record},
    }
    return res


async def get_app_user_analytics(
    request: Request,
    db: Session,
):

    query = db.query(models.AppUserAnalytics)

    app_user_analytics_all = query.all()
    app_user_analytics_all = (
        [new_data.to_dict() for new_data in app_user_analytics_all]
        if app_user_analytics_all
        else app_user_analytics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_all": app_user_analytics_all},
    }
    return res


async def get_app_user_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))

    app_user_analytics_one = query.first()

    app_user_analytics_one = (
        (
            app_user_analytics_one.to_dict()
            if hasattr(app_user_analytics_one, "to_dict")
            else vars(app_user_analytics_one)
        )
        if app_user_analytics_one
        else app_user_analytics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_one": app_user_analytics_one},
    }
    return res


async def post_app_user_analytics(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppUserAnalytics,
):
    id: Union[int, float] = raw_data.id
    session_id: str = raw_data.session_id
    action: str = raw_data.action
    version: str = raw_data.version
    timestamp: str = raw_data.timestamp
    user_agent: str = raw_data.user_agent
    locale: str = raw_data.locale
    location: str = raw_data.location
    referrer: str = raw_data.referrer
    pathname: str = raw_data.pathname
    href: str = raw_data.href
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "href": href,
        "action": action,
        "locale": locale,
        "version": version,
        "location": location,
        "pathname": pathname,
        "referrer": referrer,
        "timestamp": timestamp,
        "created_at": created_at,
        "session_id": session_id,
        "user_agent": user_agent,
    }
    new_app_user_analytics = models.AppUserAnalytics(**record_to_be_added)
    db.add(new_app_user_analytics)
    db.commit()
    db.refresh(new_app_user_analytics)
    app_user_analytics_inserted_record = new_app_user_analytics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "app_user_analytics_inserted_record": app_user_analytics_inserted_record
        },
    }
    return res


async def put_app_user_analytics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppUserAnalyticsId,
):
    id: Union[int, float] = raw_data.id
    session_id: str = raw_data.session_id
    action: str = raw_data.action
    version: str = raw_data.version
    timestamp: str = raw_data.timestamp
    user_agent: str = raw_data.user_agent
    locale: str = raw_data.locale
    location: str = raw_data.location
    referrer: str = raw_data.referrer
    pathname: str = raw_data.pathname
    href: str = raw_data.href
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))
    app_user_analytics_edited_record = query.first()

    if app_user_analytics_edited_record:
        for key, value in {
            "id": id,
            "href": href,
            "action": action,
            "locale": locale,
            "version": version,
            "location": location,
            "pathname": pathname,
            "referrer": referrer,
            "timestamp": timestamp,
            "created_at": created_at,
            "session_id": session_id,
            "user_agent": user_agent,
        }.items():
            setattr(app_user_analytics_edited_record, key, value)

        db.commit()

        db.refresh(app_user_analytics_edited_record)

        app_user_analytics_edited_record = (
            app_user_analytics_edited_record.to_dict()
            if hasattr(app_user_analytics_edited_record, "to_dict")
            else vars(app_user_analytics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_edited_record": app_user_analytics_edited_record},
    }
    return res


async def get_account_lockouts(
    request: Request,
    db: Session,
):

    query = db.query(models.AccountLockouts)

    account_lockouts_all = query.all()
    account_lockouts_all = (
        [new_data.to_dict() for new_data in account_lockouts_all]
        if account_lockouts_all
        else account_lockouts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_lockouts_all": account_lockouts_all},
    }
    return res


async def get_account_lockouts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AccountLockouts)
    query = query.filter(and_(models.AccountLockouts.id == id))

    account_lockouts_one = query.first()

    account_lockouts_one = (
        (
            account_lockouts_one.to_dict()
            if hasattr(account_lockouts_one, "to_dict")
            else vars(account_lockouts_one)
        )
        if account_lockouts_one
        else account_lockouts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_lockouts_one": account_lockouts_one},
    }
    return res


async def post_account_lockouts(
    request: Request,
    db: Session,
    raw_data: schemas.PostAccountLockouts,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    locked_at: str = convert_to_datetime(raw_data.locked_at)
    locked_until: str = raw_data.locked_until
    reason: str = raw_data.reason
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "id": id,
        "reason": reason,
        "user_id": user_id,
        "is_active": is_active,
        "locked_at": locked_at,
        "locked_until": locked_until,
    }
    new_account_lockouts = models.AccountLockouts(**record_to_be_added)
    db.add(new_account_lockouts)
    db.commit()
    db.refresh(new_account_lockouts)
    account_lockouts_inserted_record = new_account_lockouts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_lockouts_inserted_record": account_lockouts_inserted_record},
    }
    return res


async def put_account_lockouts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAccountLockoutsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    locked_at: str = convert_to_datetime(raw_data.locked_at)
    locked_until: str = raw_data.locked_until
    reason: str = raw_data.reason
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.AccountLockouts)
    query = query.filter(and_(models.AccountLockouts.id == id))
    account_lockouts_edited_record = query.first()

    if account_lockouts_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "user_id": user_id,
            "is_active": is_active,
            "locked_at": locked_at,
            "locked_until": locked_until,
        }.items():
            setattr(account_lockouts_edited_record, key, value)

        db.commit()

        db.refresh(account_lockouts_edited_record)

        account_lockouts_edited_record = (
            account_lockouts_edited_record.to_dict()
            if hasattr(account_lockouts_edited_record, "to_dict")
            else vars(account_lockouts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_lockouts_edited_record": account_lockouts_edited_record},
    }
    return res


async def delete_account_lockouts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AccountLockouts)
    query = query.filter(and_(models.AccountLockouts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        account_lockouts_deleted = record_to_delete.to_dict()
    else:
        account_lockouts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_lockouts_deleted": account_lockouts_deleted},
    }
    return res


async def delete_app_user_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_user_analytics_deleted = record_to_delete.to_dict()
    else:
        app_user_analytics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_deleted": app_user_analytics_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "email": email,
        "password": password,
        "created_at": created_at,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at": created_at,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token: str = raw_data.token
    remember_me: Union[int, float] = raw_data.remember_me
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "token": token,
        "user_id": user_id,
        "remember_me": remember_me,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token: str = raw_data.token
    remember_me: Union[int, float] = raw_data.remember_me
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "token": token,
            "user_id": user_id,
            "remember_me": remember_me,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def get_login_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.LoginAttempts)

    login_attempts_all = query.all()
    login_attempts_all = (
        [new_data.to_dict() for new_data in login_attempts_all]
        if login_attempts_all
        else login_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"login_attempts_all": login_attempts_all},
    }
    return res


async def get_login_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LoginAttempts)
    query = query.filter(and_(models.LoginAttempts.id == id))

    login_attempts_one = query.first()

    login_attempts_one = (
        (
            login_attempts_one.to_dict()
            if hasattr(login_attempts_one, "to_dict")
            else vars(login_attempts_one)
        )
        if login_attempts_one
        else login_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"login_attempts_one": login_attempts_one},
    }
    return res


async def post_login_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostLoginAttempts,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    email: str = raw_data.email
    success: Union[int, float] = raw_data.success
    ip_address: str = raw_data.ip_address
    attempted_at: str = convert_to_datetime(raw_data.attempted_at)

    record_to_be_added = {
        "id": id,
        "email": email,
        "success": success,
        "user_id": user_id,
        "ip_address": ip_address,
        "attempted_at": attempted_at,
    }
    new_login_attempts = models.LoginAttempts(**record_to_be_added)
    db.add(new_login_attempts)
    db.commit()
    db.refresh(new_login_attempts)
    login_attempts_inserted_record = new_login_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"login_attempts_inserted_record": login_attempts_inserted_record},
    }
    return res


async def put_login_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLoginAttemptsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    email: str = raw_data.email
    success: Union[int, float] = raw_data.success
    ip_address: str = raw_data.ip_address
    attempted_at: str = convert_to_datetime(raw_data.attempted_at)

    query = db.query(models.LoginAttempts)
    query = query.filter(and_(models.LoginAttempts.id == id))
    login_attempts_edited_record = query.first()

    if login_attempts_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "success": success,
            "user_id": user_id,
            "ip_address": ip_address,
            "attempted_at": attempted_at,
        }.items():
            setattr(login_attempts_edited_record, key, value)

        db.commit()

        db.refresh(login_attempts_edited_record)

        login_attempts_edited_record = (
            login_attempts_edited_record.to_dict()
            if hasattr(login_attempts_edited_record, "to_dict")
            else vars(login_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"login_attempts_edited_record": login_attempts_edited_record},
    }
    return res


async def delete_login_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LoginAttempts)
    query = query.filter(and_(models.LoginAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        login_attempts_deleted = record_to_delete.to_dict()
    else:
        login_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"login_attempts_deleted": login_attempts_deleted},
    }
    return res


async def delete_password_resets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PasswordResets)
    query = query.filter(and_(models.PasswordResets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        password_resets_deleted = record_to_delete.to_dict()
    else:
        password_resets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_deleted": password_resets_deleted},
    }
    return res
