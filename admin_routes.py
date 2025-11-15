# admin_routes.py
from flask import Blueprint, render_template, redirect, url_for, flash, jsonify
from models import Course, db
import subprocess, os

admin_bp = Blueprint('admin', __name__, template_folder='templates')

@admin_bp.route('/admin')
def admin_home():
    courses = Course.query.order_by(Course.domain).all()
    return render_template('admin.html', courses=courses)

@admin_bp.route('/admin/retrain', methods=['POST'])
def trigger_retrain():
    try:
        # run training script as a subprocess
        p = subprocess.Popen(['python','train_model.py'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, err = p.communicate()
        if p.returncode == 0:
            flash('Retraining completed successfully.', 'success')
        else:
            flash(f'Retraining failed. See server logs. {err.decode()[:200]}', 'danger')
    except Exception as e:
        flash(f'Error triggering retrain: {e}', 'danger')
    return redirect(url_for('admin.admin_home'))

@admin_bp.route('/admin/courses/json')
def admin_courses_json():
    courses = Course.query.all()
    return jsonify([c.to_dict() for c in courses])
