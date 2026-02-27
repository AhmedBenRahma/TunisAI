"""Destinations endpoint."""
from fastapi import APIRouter, HTTPException, status

from backend.core.exceptions import DestinationNotFoundError
from backend.core.logging import get_logger
from backend.models.response import DestinationDetail, DestinationListResponse, DestinationSummary

logger = get_logger(__name__)
router = APIRouter()

# Hardcoded destination database (can be extended)
DESTINATIONS = {
    "tunis": DestinationDetail(
        id="tunis",
        name="Tunis",
        region="North",
        description="The capital city of Tunisia featuring the ancient Medina, Bardo Museum, Carthage ruins, and the picturesque Sidi Bou Said.",
        eco_score=6.5,
        crowd_density="high",
        best_months=["April", "May", "September", "October"],
        avoid_months=["August"],
        highlights=[
            "Tunis Medina (UNESCO)",
            "Bardo Museum",
            "Carthage ruins",
            "Sidi Bou Said blue and white architecture",
        ],
        practical_info={
            "hours": "Monday-Sunday 8am-6pm",
            "entry_fee": "Free (museums separate)",
            "accessibility": "Partial wheelchair access",
        },
        is_unesco=True,
    ),
    "hammamet": DestinationDetail(
        id="hammamet",
        name="Hammamet",
        region="Cap Bon",
        description="Charming coastal town with beautiful beaches, jasmine gardens, and Mediterranean charm.",
        eco_score=7.0,
        crowd_density="high",
        best_months=["May", "June", "September"],
        avoid_months=["August"],
        highlights=["Sandy beaches", "Hammamet Medina", "Jasmine gardens", "Water sports"],
        practical_info={
            "hours": "Beaches accessible 24/7",
            "entry_fee": "Free",
            "accessibility": "Wheelchair accessible beaches",
        },
        is_unesco=False,
    ),
    "sousse": DestinationDetail(
        id="sousse",
        name="Sousse",
        region="Sahel",
        description="Historic city with UNESCO-listed Medina, impressive Ribat fortress, and excellent beaches.",
        eco_score=6.8,
        crowd_density="high",
        best_months=["April", "May", "September"],
        avoid_months=["August"],
        highlights=[
            "Sousse Medina (UNESCO)",
            "Ribat fortress",
            "Archaeological Museum",
            "Beach resorts",
        ],
        practical_info={
            "hours": "Museums 9am-5pm",
            "entry_fee": "5-10 TND per attraction",
            "accessibility": "Limited accessibility in Medina",
        },
        is_unesco=True,
    ),
    "kairouan": DestinationDetail(
        id="kairouan",
        name="Kairouan",
        region="Central",
        description="Holy city and Islamic center with the Great Mosque, traditional carpet weaving, and historical significance.",
        eco_score=6.5,
        crowd_density="medium",
        best_months=["October", "November", "April"],
        avoid_months=["July", "August"],
        highlights=["Great Mosque", "Carpet weaving", "Traditional souks", "Religious significance"],
        practical_info={
            "hours": "Attractions 8am-5pm",
            "entry_fee": "3-5 TND per site",
            "accessibility": "Moderate accessibility",
        },
        is_unesco=True,
    ),
    "sfax": DestinationDetail(
        id="sfax",
        name="Sfax",
        region="Southeast",
        description="Historic medina city with traditional markets and access to the Kerkennah Islands.",
        eco_score=6.0,
        crowd_density="low",
        best_months=["April", "May", "September"],
        avoid_months=["August"],
        highlights=["Medina", "Kerkennah Islands", "Traditional fishing", "Local markets"],
        practical_info={
            "hours": "Self-guided exploration",
            "entry_fee": "Free",
            "accessibility": "Partial accessibility",
        },
        is_unesco=False,
    ),
    "djerba": DestinationDetail(
        id="djerba",
        name="Djerba",
        region="Southeast",
        description="Island destination with beaches, El Ghriba Synagogue, and authentic Tunisian culture.",
        eco_score=7.2,
        crowd_density="medium",
        best_months=["April", "May", "September", "October"],
        avoid_months=["August"],
        highlights=[
            "El Ghriba Synagogue",
            "Houmt Souk",
            "Beautiful beaches",
            "Traditional pottery",
        ],
        practical_info={
            "hours": "Attractions 9am-5pm",
            "entry_fee": "2-5 TND",
            "accessibility": "Good accessibility on main roads",
        },
        is_unesco=False,
    ),
    "tozeur": DestinationDetail(
        id="tozeur",
        name="Tozeur",
        region="Southwest",
        description="Gateway to Sahara with ancient oasis town, Star Wars filming locations, and desert experiences.",
        eco_score=7.5,
        crowd_density="low",
        best_months=["November", "December", "January", "February", "March"],
        avoid_months=["June", "July", "August"],
        highlights=[
            "Chott el-Djerid salt lake",
            "Star Wars sets",
            "Oasis palmerie",
            "Desert camps",
        ],
        practical_info={
            "hours": "Day tours available year-round",
            "entry_fee": "Variable by tour",
            "accessibility": "Limited wheelchair access in desert",
        },
        is_unesco=False,
    ),
    "douz": DestinationDetail(
        id="douz",
        name="Douz",
        region="Southwest",
        description="Sahara gateway city hosting camel festival and traditional Bedouin culture.",
        eco_score=7.0,
        crowd_density="low",
        best_months=["November", "December", "January"],
        avoid_months=["June", "July", "August"],
        highlights=["Camel festival", "Desert tours", "Souk marketplace", "Bedouin camps"],
        practical_info={
            "hours": "Tours available daily",
            "entry_fee": "Free to explore, tours extra",
            "accessibility": "Limited in desert areas",
        },
        is_unesco=False,
    ),
    "tabarka": DestinationDetail(
        id="tabarka",
        name="Tabarka",
        region="Northwest",
        description="Coastal town with coral reefs, Numidian ruins, and diving opportunities.",
        eco_score=8.0,
        crowd_density="low",
        best_months=["May", "June", "September", "October"],
        avoid_months=["August"],
        highlights=[
            "Coral reefs and diving",
            "Numidian ruins",
            "Sandy beaches",
            "Fish Bazaar",
        ],
        practical_info={
            "hours": "Beaches accessible 24/7",
            "entry_fee": "Free",
            "accessibility": "Wheelchair accessible beach areas",
        },
        is_unesco=False,
    ),
    "dougga": DestinationDetail(
        id="dougga",
        name="Dougga",
        region="North",
        description="Best-preserved Roman ruins in Africa, UNESCO World Heritage Site with impressive theaters and temples.",
        eco_score=8.5,
        crowd_density="low",
        best_months=["April", "May", "September", "October"],
        avoid_months=["August"],
        highlights=[
            "Roman theater",
            "Capitol temple",
            "Ancient city layout",
            "Hill vistas",
        ],
        practical_info={
            "hours": "8am-5pm daily",
            "entry_fee": "8 TND",
            "accessibility": "Challenging terrain, limited wheelchair access",
        },
        is_unesco=True,
    ),
    "el_jem": DestinationDetail(
        id="el_jem",
        name="El Jem",
        region="Central",
        description="UNESCO site featuring one of the most impressive Roman amphitheaters outside Italy.",
        eco_score=8.0,
        crowd_density="low",
        best_months=["April", "May", "September", "October"],
        avoid_months=["August"],
        highlights=["Roman amphitheater", "Museum", "Historical context", "Photo opportunities"],
        practical_info={
            "hours": "8am-5pm daily",
            "entry_fee": "8 TND",
            "accessibility": "Good accessibility on main levels",
        },
        is_unesco=True,
    ),
    "ain_draham": DestinationDetail(
        id="ain_draham",
        name="Ain Draham",
        region="Northwest",
        description="Mountain village in cork forests with hiking trails and fresh mountain air.",
        eco_score=8.5,
        crowd_density="low",
        best_months=["April", "May", "September", "October"],
        avoid_months=["July", "August"],
        highlights=[
            "Cork forests",
            "Hiking trails",
            "Mountain scenery",
            "Traditional village",
        ],
        practical_info={
            "hours": "Self-guided exploration",
            "entry_fee": "Free",
            "accessibility": "Limited wheelchair access on trails",
        },
        is_unesco=False,
    ),
}


@router.get("/api/destinations", response_model=DestinationListResponse)
async def list_destinations() -> DestinationListResponse:
    """Get list of all destinations.
    
    Returns:
        DestinationListResponse with all destinations
    """
    try:
        destinations = []
        
        for dest_id, dest_detail in DESTINATIONS.items():
            summary = DestinationSummary(
                id=dest_detail.id,
                name=dest_detail.name,
                region=dest_detail.region,
                eco_score=dest_detail.eco_score,
                category_tags=["heritage"] if dest_detail.is_unesco else ["culture"],
                highlights=dest_detail.highlights[:2],
            )
            destinations.append(summary)
        
        logger.info("Destinations list retrieved", total=len(destinations))
        
        return DestinationListResponse(
            total_destinations=len(destinations),
            destinations=destinations,
        )
        
    except Exception as e:
        logger.error("Destinations list error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve destinations",
        )


@router.get(
    "/api/destinations/{destination_id}",
    response_model=DestinationDetail,
)
async def get_destination(destination_id: str) -> DestinationDetail:
    """Get detailed information for a specific destination.
    
    Args:
        destination_id: Destination ID
        
    Returns:
        DestinationDetail with full information
        
    Raises:
        HTTPException: If destination not found
    """
    try:
        destination_id = destination_id.lower()
        
        if destination_id not in DESTINATIONS:
            logger.warning("Destination not found", destination_id=destination_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Destination '{destination_id}' not found",
            )
        
        logger.info("Destination retrieved", destination_id=destination_id)
        
        return DESTINATIONS[destination_id]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Destination detail error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve destination",
        )
