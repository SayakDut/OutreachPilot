"""Tracking router for email opens and clicks."""

from urllib.parse import unquote
from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import Response, RedirectResponse
from sqlalchemy.orm import Session
from database import get_db
from tracking import tracking_service

router = APIRouter()


@router.get("/track/open")
async def track_open(
    lead_id: str = Query(..., description="Lead UUID"),
    variant_id: str = Query(..., description="Variant UUID"),
    db: Session = Depends(get_db)
):
    """
    Track email open event and return 1x1 transparent PNG.
    
    This endpoint is called when the tracking pixel is loaded in an email.
    It logs the open event and returns a transparent pixel image.
    """
    try:
        # Validate parameters
        lead_uuid, variant_uuid = tracking_service.validate_tracking_params(lead_id, variant_id)
        
        # Log the open event (don't fail the pixel if logging fails)
        await tracking_service.log_open_event(lead_uuid, variant_uuid, db)
        
        # Return tracking pixel
        pixel_data, headers = tracking_service.get_tracking_pixel_response()
        
        return Response(
            content=pixel_data,
            media_type="image/png",
            headers=headers
        )
        
    except HTTPException:
        # Even if parameters are invalid, return a pixel to avoid broken images
        pixel_data, headers = tracking_service.get_tracking_pixel_response()
        return Response(
            content=pixel_data,
            media_type="image/png",
            headers=headers
        )
    except Exception as e:
        # Log error but still return pixel
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in track_open: {e}")
        
        pixel_data, headers = tracking_service.get_tracking_pixel_response()
        return Response(
            content=pixel_data,
            media_type="image/png",
            headers=headers
        )


@router.get("/track/click")
async def track_click(
    lead_id: str = Query(..., description="Lead UUID"),
    variant_id: str = Query(..., description="Variant UUID"),
    url: str = Query(..., description="Target URL to redirect to"),
    db: Session = Depends(get_db)
):
    """
    Track email click event and redirect to target URL.
    
    This endpoint is called when a tracked link is clicked in an email.
    It logs the click event and redirects the user to the intended destination.
    """
    try:
        # Decode the target URL
        target_url = unquote(url)
        
        # Validate parameters
        lead_uuid, variant_uuid = tracking_service.validate_tracking_params(lead_id, variant_id)
        
        # Log the click event (don't fail the redirect if logging fails)
        await tracking_service.log_click_event(lead_uuid, variant_uuid, target_url, db)
        
        # Redirect to target URL
        return RedirectResponse(url=target_url, status_code=302)
        
    except HTTPException as e:
        # If parameters are invalid, still try to redirect if URL is valid
        try:
            target_url = unquote(url)
            if target_url.startswith(('http://', 'https://')):
                return RedirectResponse(url=target_url, status_code=302)
        except:
            pass
        
        # If we can't redirect, return error
        raise HTTPException(
            status_code=400,
            detail="Invalid tracking parameters or target URL"
        )
    except Exception as e:
        # Log error but still try to redirect
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in track_click: {e}")
        
        try:
            target_url = unquote(url)
            if target_url.startswith(('http://', 'https://')):
                return RedirectResponse(url=target_url, status_code=302)
        except:
            pass
        
        raise HTTPException(
            status_code=500,
            detail="Internal server error during click tracking"
        )


@router.get("/unsubscribe")
async def unsubscribe(
    lead_id: str = Query(..., description="Lead UUID"),
    db: Session = Depends(get_db)
):
    """
    Handle unsubscribe requests.
    
    This endpoint provides a simple unsubscribe page and logs the unsubscribe event.
    """
    try:
        # Validate lead ID
        from uuid import UUID
        lead_uuid = UUID(lead_id)
        
        # Log unsubscribe event
        tracking_service.log_unsubscribe_event(lead_uuid, db)
        
        # Return simple unsubscribe confirmation page
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Unsubscribed - OutreachPilot</title>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body { 
                    font-family: Arial, sans-serif; 
                    max-width: 600px; 
                    margin: 50px auto; 
                    padding: 20px; 
                    text-align: center;
                    background-color: #f6f7f9;
                }
                .container {
                    background: white;
                    padding: 40px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 { color: #333; margin-bottom: 20px; }
                p { color: #666; line-height: 1.6; }
                .success { color: #28a745; font-weight: bold; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>✅ Successfully Unsubscribed</h1>
                <p class="success">You have been unsubscribed from OutreachPilot emails.</p>
                <p>We're sorry to see you go! If you have any feedback about your experience, 
                please don't hesitate to reach out to us.</p>
                <p><small>This action has been logged and processed immediately.</small></p>
            </div>
        </body>
        </html>
        """
        
        return Response(
            content=html_content,
            media_type="text/html"
        )
        
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid lead ID format"
        )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in unsubscribe: {e}")
        
        # Return error page
        error_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error - OutreachPilot</title>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body { 
                    font-family: Arial, sans-serif; 
                    max-width: 600px; 
                    margin: 50px auto; 
                    padding: 20px; 
                    text-align: center;
                    background-color: #f6f7f9;
                }
                .container {
                    background: white;
                    padding: 40px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 { color: #dc3545; margin-bottom: 20px; }
                p { color: #666; line-height: 1.6; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>❌ Unsubscribe Error</h1>
                <p>We encountered an error processing your unsubscribe request.</p>
                <p>Please try again later or contact support if the problem persists.</p>
            </div>
        </body>
        </html>
        """
        
        return Response(
            content=error_html,
            media_type="text/html",
            status_code=500
        )
