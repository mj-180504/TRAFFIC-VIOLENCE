"""Analytics API endpoints for dashboard and reporting."""
from fastapi import APIRouter, Depends
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.violation import Violation

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard")
def get_analytics_dashboard(db: Session = Depends(get_db)):
    """Get analytics dashboard data."""
    try:
        # Total violations
        total = db.query(Violation).count()
        
        # Today's violations
        today = datetime.utcnow().date()
        today_start = datetime.combine(today, datetime.min.time())
        today_violations = db.query(Violation).filter(
            Violation.created_at >= today_start
        ).count()
        
        # This week's violations
        week_start = today_start - timedelta(days=today.weekday())
        week_violations = db.query(Violation).filter(
            Violation.created_at >= week_start
        ).count()
        
        # By status - using string comparison
        pending = db.query(Violation).filter(Violation.status == "pending").count()
        confirmed = db.query(Violation).filter(Violation.status == "confirmed").count()
        false_positive = db.query(Violation).filter(Violation.status == "false_positive").count()
        
        # By vehicle type
        vehicle_types = db.query(
            Violation.vehicle_class,
            func.count(Violation.id)
        ).group_by(Violation.vehicle_class).all()
        
        return {
            'summary': {
                'total_violations': total,
                'today_violations': today_violations,
                'week_violations': week_violations,
                'pending': pending,
                'confirmed': confirmed,
                'false_positives': false_positive
            },
            'by_vehicle_type': {v: c for v, c in vehicle_types},
            'hourly_distribution': {},
            'daily_distribution': {i: 0 for i in range(7)},
            'processing': {
                'currently_processing': [],
                'recent_history': []
            },
            'system': {
                'uptime_seconds': 0,
                'metrics': {}
            }
        }
    except Exception as e:
        return {
            'summary': {
                'total_violations': 0,
                'today_violations': 0,
                'week_violations': 0,
                'pending': 0,
                'confirmed': 0,
                'false_positives': 0
            },
            'by_vehicle_type': {},
            'hourly_distribution': {},
            'daily_distribution': {i: 0 for i in range(7)},
            'processing': {
                'currently_processing': [],
                'recent_history': []
            },
            'system': {
                'uptime_seconds': 0,
                'metrics': {}
            },
            'error': str(e)
        }


@router.get("/heatmap")
def get_violation_heatmap(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get violation heatmap data by hour and day."""
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        violations = db.query(Violation.created_at).filter(
            Violation.created_at >= start_date
        ).all()
        
        # Create heatmap data
        heatmap = {}
        for (created_at,) in violations:
            if created_at:
                dow = created_at.weekday()
                hour = created_at.hour
                key = f"{dow}_{hour}"
                heatmap[key] = heatmap.get(key, 0) + 1
        
        return {
            'heatmap': heatmap,
            'days': days
        }
    except Exception as e:
        return {'heatmap': {}, 'days': days, 'error': str(e)}


@router.get("/peak-hours")
def get_peak_hours(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get peak violation hours."""
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        violations = db.query(Violation.created_at).filter(
            Violation.created_at >= start_date
        ).all()
        
        # Count by hour
        hour_counts = {}
        for (created_at,) in violations:
            if created_at:
                hour = created_at.hour
                hour_counts[hour] = hour_counts.get(hour, 0) + 1
        
        sorted_hours = sorted(hour_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'peak_hours': [{'hour': h, 'count': c} for h, c in sorted_hours[:5]],
            'lowest_hours': [{'hour': h, 'count': c} for h, c in sorted_hours[-5:]]
        }
    except Exception as e:
        return {
            'peak_hours': [],
            'lowest_hours': [],
            'error': str(e)
        }


@router.get("/performance")
def get_performance_metrics():
    """Get system performance metrics."""
    return {
        'metrics': {},
        'uptime': 0,
        'processing': {
            'current': [],
            'recent': []
        }
    }
