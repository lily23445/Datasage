from sqlalchemy.orm import Session

from app.db.models import ChatMessage, ChatSession, Dataset, User
from app.models.schemas import AnalyzeResponse, ChatMessageOut, ChatSessionOut


class ChatService:
    def get_or_create_session(
        self,
        db: Session,
        dataset: Dataset,
        user: User | None,
        session_id: str | None,
    ) -> ChatSession:
        if session_id:
            session = db.get(ChatSession, session_id)
            if session and session.dataset_id == dataset.id:
                if user and session.user_id and session.user_id != user.id:
                    raise PermissionError("Session access denied")
                return session

        session = ChatSession(
            user_id=user.id if user else None,
            dataset_id=dataset.id,
            title="New conversation",
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    def get_history(self, db: Session, session_id: str, limit: int = 10) -> list[dict]:
        messages = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
            .all()
        )
        history = []
        for msg in reversed(messages):
            history.append({"role": msg.role, "content": msg.content})
        return history

    def save_exchange(
        self,
        db: Session,
        session: ChatSession,
        question: str,
        response: AnalyzeResponse,
    ) -> None:
        if not session.title or session.title == "New conversation":
            session.title = question[:80] + ("…" if len(question) > 80 else "")

        db.add(ChatMessage(session_id=session.id, role="user", content=question))
        db.add(
            ChatMessage(
                session_id=session.id,
                role="assistant",
                content=response.answer or response.clarification_message or "",
                response_json=response.model_dump_json(),
            )
        )
        db.commit()

    def list_sessions(
        self, db: Session, dataset_id: str, user: User | None
    ) -> list[ChatSessionOut]:
        q = db.query(ChatSession).filter(ChatSession.dataset_id == dataset_id)
        if user:
            q = q.filter(
                (ChatSession.user_id == user.id) | (ChatSession.user_id.is_(None))
            )
        else:
            q = q.filter(ChatSession.user_id.is_(None))
        sessions = q.order_by(ChatSession.updated_at.desc()).limit(20).all()
        return [
            ChatSessionOut(
                id=s.id,
                title=s.title,
                dataset_id=s.dataset_id,
                message_count=len(s.messages),
                created_at=s.created_at.isoformat(),
            )
            for s in sessions
        ]

    def get_messages(self, db: Session, session_id: str) -> list[ChatMessageOut]:
        session = db.get(ChatSession, session_id)
        if not session:
            raise KeyError("Session not found")
        result: list[ChatMessageOut] = []
        for msg in session.messages:
            response = None
            if msg.response_json:
                response = AnalyzeResponse.model_validate_json(msg.response_json)
            result.append(
                ChatMessageOut(
                    id=msg.id,
                    role=msg.role,  # type: ignore[arg-type]
                    content=msg.content,
                    response=response,
                    created_at=msg.created_at.isoformat(),
                )
            )
        return result


chat_service = ChatService()
