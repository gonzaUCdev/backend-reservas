from datetime import date
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, Query, status

from app.application.dto.query.queries import ListReservationsQuery
from app.application.dto.request.actor import Actor
from app.application.ports.input.reservation_use_case import ManageReservationsUseCase
from app.config.dependencies import get_reservations_use_case
from app.entrypoints.rest.v1.dto.requests import ReservationRequest
from app.entrypoints.rest.v1.dto.responses import ErrorResponse, ReservationResponse
from app.entrypoints.rest.v1.mappers.api_mappers import (
    to_create_reservation_command,
    to_reservation_response,
    to_update_reservation_command,
)
from app.entrypoints.rest.v1.security import get_current_actor

router = APIRouter(
    prefix="/api/v1/reservations",
    tags=["3. Reservas de salas"],
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)


@router.post("", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED,
             summary="Crear una reserva (queda a nombre del usuario del token)")
def create_reservation(
    body: ReservationRequest,
    actor: Actor = Depends(get_current_actor),
    service: ManageReservationsUseCase = Depends(get_reservations_use_case),
):
    return to_reservation_response(service.create(actor, to_create_reservation_command(body)))


@router.get("", response_model=List[ReservationResponse],
            summary="Listar reservas (ADMIN ve todas, USER solo las suyas)")
def list_reservations(
    room: Optional[str] = Query(None, examples=["SALA-A"]),
    status_filter: Optional[Literal["ACTIVE", "CANCELLED"]] = Query(None, alias="status"),
    day: Optional[date] = Query(None),
    actor: Actor = Depends(get_current_actor),
    service: ManageReservationsUseCase = Depends(get_reservations_use_case),
):
    query = ListReservationsQuery(room=room, status=status_filter, day=day)
    return [to_reservation_response(r) for r in service.list(actor, query)]


@router.get("/{reservation_id}", response_model=ReservationResponse,
            summary="Consultar una reserva por id")
def get_reservation(
    reservation_id: int,
    actor: Actor = Depends(get_current_actor),
    service: ManageReservationsUseCase = Depends(get_reservations_use_case),
):
    return to_reservation_response(service.get(actor, reservation_id))


@router.put("/{reservation_id}", response_model=ReservationResponse,
            summary="Reprogramar una reserva (sala, dia, horas y motivo)")
def update_reservation(
    reservation_id: int,
    body: ReservationRequest,
    actor: Actor = Depends(get_current_actor),
    service: ManageReservationsUseCase = Depends(get_reservations_use_case),
):
    command = to_update_reservation_command(reservation_id, body)
    return to_reservation_response(service.update(actor, command))


@router.patch("/{reservation_id}/cancel", response_model=ReservationResponse,
              summary="Cancelar una reserva (libera la sala)")
def cancel_reservation(
    reservation_id: int,
    actor: Actor = Depends(get_current_actor),
    service: ManageReservationsUseCase = Depends(get_reservations_use_case),
):
    return to_reservation_response(service.cancel(actor, reservation_id))


@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Eliminar una reserva")
def delete_reservation(
    reservation_id: int,
    actor: Actor = Depends(get_current_actor),
    service: ManageReservationsUseCase = Depends(get_reservations_use_case),
):
    service.delete(actor, reservation_id)
