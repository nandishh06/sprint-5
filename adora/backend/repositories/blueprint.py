"""
Blueprint repository — SQLAlchemy-backed persistence.

Accepts an optional session for Unit of Work integration.
When no session is provided, each method creates its own (standalone mode).
"""

import json
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import AsyncSessionLocal
from ..models.blueprint import (
    GrowthBlueprint as BlueprintModel,
    BlueprintAction as ActionModel,
    BlueprintMilestone as MilestoneModel,
)
from ..models.enums import BlueprintStatus


class BlueprintRepository:
    """SQLAlchemy-backed persistence for Growth Blueprints, Actions, Milestones."""

    def __init__(self, session: Optional[AsyncSession] = None):
        self._shared_session = session

    @asynccontextmanager
    async def _session_scope(self) -> AsyncGenerator[AsyncSession, None]:
        """Yield shared session if in UoW mode, else a new session."""
        if self._shared_session is not None:
            yield self._shared_session
        else:
            async with AsyncSessionLocal() as session:
                yield session

    async def _flush_or_commit(self, session: AsyncSession) -> None:
        """Flush in shared session mode, commit in standalone mode."""
        if self._shared_session is None:
            await session.commit()
        else:
            await session.flush()

    async def create_blueprint(
        self,
        business_id: str,
        name: str,
        summary: str,
        strategy: Optional[Dict[str, Any]] = None,
        platform_recommendations: Optional[Dict[str, Any]] = None,
        budget_recommendation: Optional[Dict[str, Any]] = None,
        risks: Optional[List[Dict[str, Any]]] = None,
        expected_outcomes: Optional[Dict[str, str]] = None,
        version: str = "1.0",
        status: str = "active",
    ) -> Dict[str, Any]:
        async with self._session_scope() as session:
            b_id = uuid.UUID(business_id) if self._valid_uuid(business_id) else uuid.uuid4()
            bp_status = BlueprintStatus.ACTIVE if status == "active" else BlueprintStatus.DRAFT
            blueprint = BlueprintModel(
                business_id=b_id,
                name=name,
                version=version,
                status=bp_status,
                summary=summary,
                strategy=BlueprintRepository._json_dumps(strategy),
                platform_recommendations=BlueprintRepository._json_dumps(platform_recommendations),
                budget_recommendation=BlueprintRepository._json_dumps(budget_recommendation),
                expected_outcomes=BlueprintRepository._json_dumps(expected_outcomes),
                risks=BlueprintRepository._json_dumps(risks),
                is_active=True,
                generated_by="ai",
            )
            session.add(blueprint)
            await self._flush_or_commit(session)
            await session.refresh(blueprint)
            return self._blueprint_to_dict(blueprint)

    async def get_blueprint(self, blueprint_id: str) -> Optional[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(blueprint_id):
                return None
            result = await session.execute(
                select(BlueprintModel).where(BlueprintModel.id == uuid.UUID(blueprint_id))
            )
            bp = result.scalar_one_or_none()
            return self._blueprint_to_dict(bp) if bp else None

    async def get_blueprints_by_business(
        self, business_id: str
    ) -> List[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(business_id):
                return []
            result = await session.execute(
                select(BlueprintModel)
                .where(BlueprintModel.business_id == uuid.UUID(business_id))
                .order_by(BlueprintModel.created_at.desc())
            )
            return [self._blueprint_to_dict(b) for b in result.scalars().all()]

    async def get_active_blueprint(
        self, business_id: str
    ) -> Optional[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(business_id):
                return None
            result = await session.execute(
                select(BlueprintModel)
                .where(
                    BlueprintModel.business_id == uuid.UUID(business_id),
                    BlueprintModel.is_active == True,
                )
                .order_by(BlueprintModel.created_at.desc())
                .limit(1)
            )
            bp = result.scalar_one_or_none()
            return self._blueprint_to_dict(bp) if bp else None

    async def create_blueprint_actions(
        self,
        blueprint_id: str,
        actions: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(blueprint_id):
                return []
            bp_uid = uuid.UUID(blueprint_id)
            created = []
            for action in actions:
                depends_on = action.get("depends_on", [])
                record = ActionModel(
                    blueprint_id=bp_uid,
                    title=action.get("title", ""),
                    description=action.get("description", ""),
                    action_type=action.get("action_type", "setup"),
                    priority=action.get("priority", 1),
                    order=action.get("order", 0),
                    is_completed=False,
                    estimated_effort=action.get("estimated_effort", "hours"),
                    depends_on=BlueprintRepository._json_dumps(depends_on) if isinstance(depends_on, (list, dict)) else depends_on,
                )
                session.add(record)
                created.append(record)
            await self._flush_or_commit(session)
            for record in created:
                await session.refresh(record)
            return [self._action_to_dict(a) for a in created]

    async def get_blueprint_actions(
        self, blueprint_id: str
    ) -> List[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(blueprint_id):
                return []
            result = await session.execute(
                select(ActionModel)
                .where(ActionModel.blueprint_id == uuid.UUID(blueprint_id))
                .order_by(ActionModel.order)
            )
            return [self._action_to_dict(a) for a in result.scalars().all()]

    async def create_blueprint_milestones(
        self,
        blueprint_id: str,
        milestones: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(blueprint_id):
                return []
            bp_uid = uuid.UUID(blueprint_id)
            created = []
            for milestone in milestones:
                record = MilestoneModel(
                    blueprint_id=bp_uid,
                    title=milestone.get("title", ""),
                    description=milestone.get("description", ""),
                    target_week=milestone.get("target_week", 1),
                    metric_target=milestone.get("metric_target", ""),
                    metric_value=milestone.get("metric_value", ""),
                    is_achieved=False,
                )
                session.add(record)
                created.append(record)
            await self._flush_or_commit(session)
            for record in created:
                await session.refresh(record)
            return [self._milestone_to_dict(m) for m in created]

    async def get_blueprint_milestones(
        self, blueprint_id: str
    ) -> List[Dict[str, Any]]:
        async with self._session_scope() as session:
            if not self._valid_uuid(blueprint_id):
                return []
            result = await session.execute(
                select(MilestoneModel)
                .where(MilestoneModel.blueprint_id == uuid.UUID(blueprint_id))
                .order_by(MilestoneModel.target_week)
            )
            return [self._milestone_to_dict(m) for m in result.scalars().all()]

    # ── Helpers ──────────────────────────────────────────────────

    @staticmethod
    def _valid_uuid(value: str) -> bool:
        try:
            uuid.UUID(value)
            return True
        except (ValueError, AttributeError):
            return False

    @staticmethod
    def _json_dumps(value: Any) -> Optional[str]:
        """Serialize a value to JSON string. Safe for SQLite Text columns."""
        if value is None:
            return None
        if isinstance(value, str):
            return value
        return json.dumps(value)

    @staticmethod
    def _json_load(value: Any) -> Any:
        if isinstance(value, (dict, list)):
            return value
        if isinstance(value, str):
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        return {}

    @staticmethod
    def _blueprint_to_dict(bp: BlueprintModel) -> Dict[str, Any]:
        return {
            "id": str(bp.id),
            "business_id": str(bp.business_id),
            "name": bp.name,
            "version": bp.version,
            "status": bp.status.value if hasattr(bp.status, 'value') else str(bp.status),
            "summary": bp.summary,
            "strategy": BlueprintRepository._json_load(bp.strategy),
            "platform_recommendations": BlueprintRepository._json_load(bp.platform_recommendations),
            "budget_recommendation": BlueprintRepository._json_load(bp.budget_recommendation),
            "risks": BlueprintRepository._json_load(bp.risks),
            "expected_outcomes": BlueprintRepository._json_load(bp.expected_outcomes),
            "is_active": bp.is_active,
            "generated_by": bp.generated_by,
            "created_at": bp.created_at.isoformat() if bp.created_at else "",
            "updated_at": bp.updated_at.isoformat() if bp.updated_at else "",
        }

    @staticmethod
    def _action_to_dict(action: ActionModel) -> Dict[str, Any]:
        depends = action.depends_on
        if isinstance(depends, str):
            try:
                depends = json.loads(depends)
            except (json.JSONDecodeError, TypeError):
                depends = []
        return {
            "id": str(action.id),
            "blueprint_id": str(action.blueprint_id),
            "title": action.title,
            "description": action.description,
            "action_type": action.action_type,
            "priority": action.priority,
            "order": action.order,
            "is_completed": action.is_completed,
            "estimated_effort": action.estimated_effort,
            "depends_on": depends or [],
        }

    @staticmethod
    def _milestone_to_dict(milestone: MilestoneModel) -> Dict[str, Any]:
        return {
            "id": str(milestone.id),
            "blueprint_id": str(milestone.blueprint_id),
            "title": milestone.title,
            "description": milestone.description,
            "target_week": milestone.target_week,
            "metric_target": milestone.metric_target,
            "metric_value": milestone.metric_value,
            "is_achieved": milestone.is_achieved,
        }
