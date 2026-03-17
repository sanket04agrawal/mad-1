from flask import Flask, redirect, session, render_template, url_for, request, flash , jsonify
from flask_sqlalchemy import SQLAlchemy
#from flask_migrate import Migrate
from sqlalchemy.exc import IntegrityError
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

app = Flask(__name__)

app.config['SECRET_KEY'] = 'secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)
#migrate = Migrate(app, db)






class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False, unique=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)


class Influencer(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False, unique=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100))
    category = db.Column(db.String(100))
    niche = db.Column(db.String(100))
    reach = db.Column(db.Integer)
    flagged = db.Column(db.Boolean, default=False)

    ad_requests = db.relationship('AdRequest', backref='influencer', lazy=True)


class Sponsor(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False, unique=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(50), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    industry = db.Column(db.String(100), nullable=False)
    budget = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    flagged = db.Column(db.Boolean, default=False)  

    campaigns = db.relationship('Campaign', backref='sponsor', lazy=True)


class Campaign(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sponsor_id = db.Column(db.Integer, db.ForeignKey('sponsor.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.DateTime)
    budget = db.Column(db.Float, nullable=False)
    visibility = db.Column(db.String(10), nullable=False)  # public, private
    goals = db.Column(db.String(500))
    status = db.Column(db.String(20), default='Active')  # Active, Inactive, Completed
    niche_id = db.Column(db.Integer, db.ForeignKey('niche.id'), nullable=False)
    ad_requests = db.relationship('AdRequest', backref='campaign', lazy=True)
    
class Niche(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    campaigns = db.relationship('Campaign', backref='niche', lazy=True)
   


class AdRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    influencer_id = db.Column(db.Integer, db.ForeignKey('influencer.id'), nullable=False)
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaign.id'), nullable=False)
    messages = db.Column(db.String(500))
    requirements = db.Column(db.String(500))
    payment_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Pending, Accepted, Rejected
    
    

    # Removed explicit backref declarations as they are handled in Campaign and Influencer

class InfluencerRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sponsor_id = db.Column(db.Integer, db.ForeignKey('sponsor.id'), nullable=False)
    influencer_id = db.Column(db.Integer, db.ForeignKey('influencer.id'), nullable=False)
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaign.id'), nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Pending, Accepted, Rejected
    
    sponsor = db.relationship('Sponsor', backref=db.backref('influencer_requests', lazy=True))
    influencer = db.relationship('Influencer', backref=db.backref('influencer_requests', lazy=True))
    campaign = db.relationship('Campaign', backref=db.backref('influencer_requests', lazy=True))



class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, nullable=False)
    receiver_id = db.Column(db.Integer, nullable=False)
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaign.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    campaign = db.relationship('Campaign', backref=db.backref('messages', lazy=True))




    
    




@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        user_type = request.form['user_type']

        if user_type == 'influencer':
            name = request.form.get('name')
            category = request.form.get('category')
            niche = request.form.get('niche')
            reach = request.form.get('reach')

            new_inf = Influencer(username=username, email=email, password=password, name=name, category=category, niche=niche, reach=reach)
            db.session.add(new_inf)
        elif user_type == 'sponsor':
            company_name = request.form.get('company_name')
            industry = request.form.get('industry')
            budget = request.form.get('budget')
            description = request.form.get('description')

            new_sp = Sponsor(username=username, email=email, password=password, company_name=company_name, industry=industry, budget=budget, description=description)
            db.session.add(new_sp)
        else:
            return "Invalid user type", 400

        try:
            db.session.commit()
            flash("User registered successfully")
            return redirect('/login')
        except IntegrityError:
            db.session.rollback()
            return "Username or email already exists", 400

    return render_template('register.html')







    
    
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        if role == 'influencer':
            influencer = Influencer.query.filter_by(email=email, password=password).first()
            if influencer and not influencer.flagged:
                session['username'] = influencer.username
                session['user_id'] = influencer.id
                session['user_type'] = 'influencer'
                return redirect('/influencer_dashboard')
            else:
                flash('Invalid email, password, or account flagged for influencer', 'error')

        elif role == 'sponsor':
            sponsor = Sponsor.query.filter_by(email=email, password=password).first()
            if sponsor and not sponsor.flagged:
                session['username'] = sponsor.username
                session['user_id'] = sponsor.id
                session['user_type'] = 'sponsor'
                return redirect('/sponsor_dashboard')
            else:
                flash('Invalid email, password, or account flagged for sponsor', 'error')

        else:
            flash('Please select a valid role', 'error')

    return render_template('login.html')




   






#these are the routes for influencer

@app.route('/influencer_dashboard')
def influencer_dashboard():
    if 'username' or 'user_id' in session:
        influencer_id = session['user_id']
        influencer = Influencer.query.get_or_404(influencer_id)

        # Fetch only approved ad requests for the influencer
        ad_requests = AdRequest.query.filter_by(influencer_id=influencer.id, status='Accepted').all()
        active_campaigns = [request.campaign for request in ad_requests]

        # Fetch all campaigns created by sponsors
        all_campaigns = Campaign.query.all()
        influencer_requests = InfluencerRequest.query.filter_by(influencer_id=influencer.id).all()
        

        return render_template('influencer_dashboard.html', influencer=influencer, active_campaigns=active_campaigns, all_campaigns=all_campaigns,influencer_requests =influencer_requests )
    
    return redirect(url_for('login'))




@app.route('/about', methods=['GET', 'POST'])
def about():
    if 'username' in session:
        influencer_id = session['user_id']
        influencer = Influencer.query.get_or_404(influencer_id)

        if request.method == 'POST':
            influencer.name = request.form['name']
            influencer.category = request.form['category']
            influencer.niche = request.form['niche']
            influencer.reach = request.form['reach']
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('about'))

        return render_template('about.html', influencer=influencer)

    return redirect(url_for('login'))


# influncer send request to sponsor
@app.route('/request_ad/<int:campaign_id>', methods=['POST'])
def request_ad(campaign_id):
    if 'user_id' in session:
        influencer_id = session['user_id']
        
        # Check if an ad request already exists for this influencer and campaign
        existing_request = AdRequest.query.filter_by(influencer_id=influencer_id, campaign_id=campaign_id).first()
        if existing_request:
            flash('You have already requested an ad for this campaign.', 'error')
            return redirect(url_for('influencer_dashboard'))

        # Fetch the campaign and ensure it exists
        campaign = Campaign.query.get_or_404(campaign_id)
        
        # Create a new ad request
        ad_request = AdRequest(influencer_id=influencer_id, campaign_id=campaign_id, payment_amount=campaign.budget)
        db.session.add(ad_request)
        db.session.commit()
        
        flash('Ad request sent successfully!', 'success')
        return redirect(url_for('influencer_dashboard'))
    
    flash('Please log in to request an ad.', 'warning')
    return redirect(url_for('login'))



@app.route('/respond_influencer_request/<int:request_id>', methods=['POST'])
def respond_influencer_request(request_id):
    if 'user_id' in session or 'username' in session:
        influencer_id = session['user_id']
        influencer_request = InfluencerRequest.query.get_or_404(request_id)
        if influencer_request.influencer_id != influencer_id:
            flash('Unauthorized action.', 'error')
            return redirect(url_for('influencer_dashboard'))
        
        action = request.form['action']
        if action == 'accept':
            influencer_request.status = 'Accepted'
        elif action == 'reject':
            influencer_request.status = 'Rejected'
        db.session.commit()
        flash('Request responded successfully!', 'success')
        return redirect(url_for('influencer_dashboard'))
    return redirect(url_for('login'))



@app.route('/send_message', methods=['POST'])
def send_message():
    if 'user_id' in session:
        sender_id = session['user_id']
        receiver_id = request.form['receiver_id']
        campaign_id = request.form['campaign_id']
        content = request.form['message_content']

        new_message = Message(
            sender_id=sender_id,
            receiver_id=receiver_id,
            campaign_id=campaign_id,
            content=content
        )
        db.session.add(new_message)
        db.session.commit()
        flash('Message sent successfully!', 'success')

        return redirect(url_for('influencer_dashboard'))

    return redirect(url_for('login'))

    

# these are the routes of sponsor

@app.route('/sponsor_dashboard')
def sponsor_dashboard():
    if 'username' or 'user_id' in session:
        username = session['username']
        sponsor = Sponsor.query.filter_by(username=username).first()
        if sponsor:
            campaigns = Campaign.query.filter_by(sponsor_id=sponsor.id).all()  # Fetch campaigns
            ad_requests = AdRequest.query.all()
            influencers = Influencer.query.all() 
            influencer_requests = InfluencerRequest.query.all()
            niches = Niche.query.all()
            
                # Fetch messages sent or received by the sponsor
            messages = Message.query.all()
            return render_template('sponsor_dashboard.html', sponsor=sponsor, campaigns=campaigns, ad_requests = ad_requests,influencers = influencers,influencer_requests=influencer_requests,messages=messages,niches=niches,update_chart=True)  # Pass campaigns to template
    return "User not logged in"  # Handle case when user is not logged in or sponsor not found




    
    



    
    
@app.route('/create_niche', methods=['POST'])
def create_niche():
    niche_name = request.form['niche_name']
    new_niche = Niche(name=niche_name)
    db.session.add(new_niche)
    db.session.commit()
    return redirect(url_for('sponsor_dashboard'))
    


    










@app.route('/sp_profile', methods=['GET', 'POST'])
def sp_profile():
    sponsor_id = session.get('user_id')
    if not sponsor_id or session.get('user_type') != 'sponsor':
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))

    sponsor = Sponsor.query.get_or_404(sponsor_id)

    if request.method == 'POST':
        sponsor.company_name = request.form['company_name']
        sponsor.industry = request.form['industry']
        sponsor.budget = request.form['budget']
        sponsor.description = request.form['description']

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('sp_profile'))

    return render_template('sp_profile.html', sponsor=sponsor)


@app.route('/sp_campaigns')
def sp_campaigns():
    if 'username' in session:
        sponsor_id = session['user_id']
        sponsor = Sponsor.query.get_or_404(sponsor_id)
        campaigns = sponsor.campaigns
        niches = Niche.query.all()
        return render_template('sp_campaigns.html', sponsor=sponsor, campaigns=campaigns,niches=niches)
    return redirect(url_for('login'))





@app.route('/create_campaign', methods=['GET', 'POST'])
def create_campaign():
    if 'user_id' not in session or session.get('user_type') != 'sponsor':
        flash('You need to be logged in as a sponsor to create a campaign.', 'error')
        return redirect(url_for('login'))
    
    
    if request.method == 'POST':
        # Retrieve form data
        niche_id = request.form['niche_id']
        name = request.form['campaign_name']  # Ensure you use 'campaign_name'
        description = request.form['description']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        budget = request.form['budget']
        visibility = request.form['visibility']
        goals = request.form['goals']
        
        # Assuming you have a way to get the logged-in sponsor's ID
        sponsor_id = session['user_id']  # or however you track the logged-in user

        # Create a new Campaign object
        new_campaign = Campaign(
            sponsor_id=sponsor_id,
            name=name,
            description=description,
            start_date=datetime.strptime(start_date, '%Y-%m-%d'),
            end_date=datetime.strptime(end_date, '%Y-%m-%d'),
            budget=float(budget),
            visibility=visibility,
            goals=goals,
            niche_id=niche_id)
        

        # Add the new campaign to the database session
        db.session.add(new_campaign)
        db.session.commit()
        
        flash("Campaign created successfully!")
        return redirect('/sponsor_dashboard')  # Redirect to the sponsor dashboard

    return render_template('create_campaign.html')  # Render the form if GET request





@app.route('/sp_search', methods=['GET', 'POST'])
def search():
    results = None
    if request.method == 'POST':
        query = request.form['query']
        
        # Search in influencers
        influencer_results = Influencer.query.filter(
            (Influencer.name.ilike(f'%{query}%')) | 
            (Influencer.niche.ilike(f'%{query}%')) | 
            (Influencer.category.ilike(f'%{query}%')) |
            (Influencer.reach.ilike(f'%{query}%'))
        ).all()
        
        # Search in sponsors
        sponsor_results = Sponsor.query.filter(
            (Sponsor.company_name.ilike(f'%{query}%')) | 
            (Sponsor.industry.ilike(f'%{query}%')) | 
            (Sponsor.username.ilike(f'%{query}%'))
        ).all()
        
        # Search in campaigns
        campaign_results = Campaign.query.filter(
            Campaign.name.ilike(f'%{query}%')
        ).all()

        # Search in niches
        niche_results = Niche.query.filter(
            Niche.name.ilike(f'%{query}%')
        ).all()

        # Gather campaigns related to the found niches
        niche_campaigns = []
        for niche in niche_results:
            niche_campaigns.extend(Campaign.query.filter_by(niche_id=niche.id).all())

        # Combine all results
        results = {
            'influencers': influencer_results,
            'sponsors': sponsor_results,
            'campaigns': campaign_results,
            'niches': niche_results,
            'niche_campaigns': niche_campaigns
        }

    return render_template('sp_search.html', results=results)


















@app.route('/respond_ad_request/<int:request_id>', methods=['POST'])
def respond_ad_request(request_id):
    if 'username' in session:
        ad_request = AdRequest.query.get_or_404(request_id)
        if ad_request.campaign.sponsor_id == session['user_id']:
            action = request.form['action']
            if action == 'accept':
                ad_request.status = 'Accepted'
            elif action == 'reject':
                ad_request.status = 'Rejected'
            db.session.commit()
            flash('Ad request response sent successfully!', 'success')
            # Use the correct format for url_for
            return redirect(url_for('view_niche', niche_id=ad_request.campaign.niche_id))
    return redirect(url_for('login'))






@app.route('/send_influencer_request', methods=['POST'])
def send_influencer_request():
    if 'user_id' in session and session.get('user_type') == 'sponsor':
        sponsor_id = session['user_id']
        campaign_id = request.form['campaign_id']
        influencer_id = request.form['influencer_id']

        # Check if the request already exists
        existing_request = InfluencerRequest.query.filter_by(
            sponsor_id=sponsor_id,
            influencer_id=influencer_id,
            campaign_id=campaign_id
        ).first()

        if existing_request:
            flash('Request already sent to this influencer for this campaign.', 'warning')
            return redirect(url_for('sponsor_dashboard'))

        # Create a new request if it doesn't exist
        new_request = InfluencerRequest(sponsor_id=sponsor_id, influencer_id=influencer_id, campaign_id=campaign_id)
        db.session.add(new_request)
        db.session.commit()
        flash('Request sent to influencer successfully!', 'success')
        return redirect(url_for('sponsor_dashboard'))
    
    return redirect(url_for('login'))







@app.route('/edit_campaign/<int:campaign_id>', methods=['GET', 'POST'])
def edit_campaign(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    
    # Ensure only the sponsor who created the campaign can edit it
    if campaign.sponsor_id != session['user_id']:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('sponsor_dashboard'))
    
    if request.method == 'POST':
        campaign.name = request.form['name']
        campaign.description = request.form['description']
        campaign.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d')
        campaign.end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d')
        campaign.budget = float(request.form['budget'])
        campaign.status = request.form['status']
        
        db.session.commit()
        flash('Campaign updated successfully!', 'success')
        return redirect(url_for('sponsor_dashboard'))
    
    return render_template('edit_campaign.html', campaign=campaign)









@app.route('/messages/<int:campaign_id>')
def view_messages(campaign_id):
    if 'user_id' in session:
        user_id = session['user_id']
        messages = Message.query.filter_by(campaign_id=campaign_id).order_by(Message.timestamp).all()
        campaign = Campaign.query.get_or_404(campaign_id)
        influencers = Influencer.query.all()  # Get all influencers

        return render_template('sponsor_dashboard.html', messages=messages, campaign=campaign, influencers=influencers)

    return redirect(url_for('login'))





'''@app.route('/delete_campaign/<int:campaign_id>', methods=['POST'])
def delete_campaign(campaign_id):
    campaign = Campaign.query.get(campaign_id)
    if campaign:
        # Delete related records first
        InfluencerRequest.query.filter_by(campaign_id=campaign_id).delete()
        db.session.delete(campaign)
        db.session.commit()
        flash('Campaign deleted successfully.', 'success')
    else:
        flash('Campaign not found.', 'error')
    return redirect(url_for('sponsor_dashboard', update_chart=True))'''
    
    
    
@app.route('/delete_campaign/<int:campaign_id>', methods=['POST'])
def delete_campaign(campaign_id):
    try:
        # Fetch the campaign to be deleted
        campaign = Campaign.query.get(campaign_id)
        if campaign:
            # Delete related ad requests and influencer requests
            AdRequest.query.filter_by(campaign_id=campaign_id).delete()
            InfluencerRequest.query.filter_by(campaign_id=campaign_id).delete()

            # Now delete the campaign itself
            db.session.delete(campaign)
            db.session.commit()
            flash('Campaign deleted successfully.', 'success')
        else:
            flash('Campaign not found.', 'error')
    except SQLAlchemyError as e:
        # Handle any exceptions that might occur
        db.session.rollback()
        flash('An error occurred while deleting the campaign.', 'error')

    return redirect(url_for('sponsor_dashboard', update_chart=True))   






@app.route('/remove_request/<int:request_id>', methods=['POST'])
def remove_request(request_id):
    request = InfluencerRequest.query.get(request_id)
    if request:
        db.session.delete(request)
        db.session.commit()
        flash('Request removed successfully.', 'success')
    else:
        flash('Request not found.', 'error')
    return redirect(url_for('sponsor_dashboard'))





@app.route('/delete_message/<int:message_id>', methods=['POST'])
def delete_message(message_id):
    if 'username' in session:
        username = session['username']
        sponsor = Sponsor.query.filter_by(username=username).first()
        
        if sponsor:
            # Find the message by ID and verify the sponsor is the receiver
            message = Message.query.get(message_id)
            
            if message and message.receiver_id == sponsor.id:
                db.session.delete(message)
                db.session.commit()
                flash('Message deleted successfully!', 'success')
            else:
                flash('You are not authorized to delete this message.', 'danger')
        
    return redirect(url_for('sponsor_dashboard'))





@app.route('/view_niche/<int:niche_id>')
def view_niche(niche_id):
    # Fetch campaigns associated with the given niche_id
    campaigns = Campaign.query.filter_by(niche_id=niche_id).all()
    niche = Niche.query.get(niche_id)
    ad_requests = AdRequest.query.all()
    
    
    if not niche:
        return "Niche not found", 404

    return render_template('view_niche.html', campaigns=campaigns, niche=niche , ad_requests=ad_requests)




# these are routes for admin





@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = Admin.query.filter_by(username=username, password=password).first()
        if admin:
            session['admin_username'] = admin.username
            print(f'Session set for admin: {admin.username}')  # Debug print
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    return render_template('admin_login.html')


@app.route('/admin_dashboard')
def admin_dashboard():
    print('admin_dashboard route called')  # Debug print
    if 'admin_username' in session:
        admin_username = session['admin_username']
        influencers = Influencer.query.all()
        sponsors = Sponsor.query.all()
        campaigns = Campaign.query.all()
        return render_template('admin_dashboard.html', admin_username=admin_username, influencers=influencers, sponsors=sponsors, campaigns=campaigns)
    else:
        print('admin_username not in session')  # Debug print
    return redirect(url_for('admin_login'))





@app.route('/flag_user/<user_type>/<int:user_id>', methods=['POST'])
def flag_user(user_type, user_id):
    if 'admin_username' in session:
        if user_type == 'influencer':
            user = Influencer.query.get_or_404(user_id)
        elif user_type == 'sponsor':
            user = Sponsor.query.get_or_404(user_id)
        else:
            flash('Invalid user type', 'error')
            return redirect(url_for('admin_dashboard'))

        user.flagged = True
        db.session.commit()
        flash(f'{user_type.capitalize()} flagged successfully', 'success')
        return redirect(url_for('admin_dashboard'))

    return redirect(url_for('admin_login'))


@app.route('/chart_data')
def chart_data():
    campaigns_count = Campaign.query.count()
    influencers_count = Influencer.query.count()
    sponsors_count = Sponsor.query.count()
    ad_requests_count = AdRequest.query.count()

    data = {
        'campaigns_count': campaigns_count,
        'influencers_count': influencers_count,
        'sponsors_count': sponsors_count,
        'ad_requests_count': ad_requests_count
    }

    return jsonify(data)



@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

# main app file




if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)



# end