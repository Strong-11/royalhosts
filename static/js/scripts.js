  // Hide/show social bar on scroll
  let lastScrollTop = 0;
  const socialBar = document.getElementById('socialTopBar');
  
  window.addEventListener('scroll', function() {
    let scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    
    if (scrollTop > lastScrollTop && scrollTop > 100) {

      socialBar.classList.add('hidden');

    } else {

      socialBar.classList.remove('hidden');

    }
    
    lastScrollTop = scrollTop;
  });

// Hide/show topnavbar on scroll
  document.addEventListener('DOMContentLoaded', function() {
      const topNavbar = document.getElementById('topNavbar');
      const mainNavbar = document.getElementById('main-navbar');
      let lastScrollTop = 0;
      
      // Function to check if current device is desktop
      function isDesktop() {
        return window.innerWidth >= 768;
      }
      
      // Function to handle scroll behavior
      function handleScroll() {
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        
        // When scrolling down
        if (scrollTop > lastScrollTop && scrollTop > 100) {
          topNavbar.classList.add('hide');
          mainNavbar.classList.add('top-navbar-hidden');
        } 
        // When scrolling up
        else {
          topNavbar.classList.remove('hide');
          mainNavbar.classList.remove('top-navbar-hidden');
        }
        
        lastScrollTop = scrollTop;
      }
      
      // Function to handle resize behavior
      function handleResize() {
        if (isDesktop()) {
          window.addEventListener('scroll', handleScroll);
        } else {
          window.removeEventListener('scroll', handleScroll);
          topNavbar.classList.add('hide');
          mainNavbar.classList.add('top-navbar-hidden');
        }
      }
      
      // Initial setup based on current device
      if (isDesktop()) {
        window.addEventListener('scroll', handleScroll);
        topNavbar.classList.remove('hide');
        mainNavbar.classList.remove('top-navbar-hidden');
      } else {
        topNavbar.classList.add('hide');
        mainNavbar.classList.add('top-navbar-hidden');
      }
      window.addEventListener('resize', handleResize);
    });


// Hide news section on events page
  document.addEventListener('DOMContentLoaded', function() {
    const currentPath = window.location.pathname;
    const newsSection = document.getElementById('newsSection');
    
    if (currentPath.includes('events')) {
      if (newsSection) {
        newsSection.style.display = 'none';
      }
    }
  });


//Puase sliding during the video playing
  document.addEventListener('DOMContentLoaded', function () {
    const videoCarousel = document.querySelector('#videoCarousel');
    if (videoCarousel) {
        const carousel = bootstrap.Carousel.getOrCreateInstance(videoCarousel);

        videoCarousel.querySelectorAll('video').forEach(video => {
            video.addEventListener('play', () => {
                carousel.pause();
            });

            video.addEventListener('pause', () => {
                if (video.currentTime < video.duration) {  
                    carousel.cycle();
                }
            });

            video.addEventListener('ended', () => {
                carousel.cycle();
            });
        });
    }
});

// Chatbot functionality
  document.addEventListener('DOMContentLoaded', function() {
    const chatbotButton = document.getElementById('chatbotButton');
    const chatbotWindow = document.getElementById('chatbotWindow');
    const closeChat = document.getElementById('closeChat');
    const chatMessages = document.getElementById('chatMessages');
    const userInput = document.getElementById('userInput');
    const sendMessage = document.getElementById('sendMessage');
    const typingIndicator = document.getElementById('typingIndicator');
    
    // Toggle chat window
    chatbotButton.addEventListener('click', function() {
      chatbotWindow.classList.toggle('active');
      userInput.focus();
    });
    
    closeChat.addEventListener('click', function() {
      chatbotWindow.classList.remove('active');
    });
    
    // Send message function
    function sendUserMessage() {
      const message = userInput.value.trim();
      if (message === '') return;
      
      // Add user message to chat
      addMessage(message, 'user');
      userInput.value = '';
      
      // Show typing indicator
      typingIndicator.style.display = 'flex';
      chatMessages.scrollTop = chatMessages.scrollHeight;
      
      // Process message and generate response after a short delay
      setTimeout(function() {
        typingIndicator.style.display = 'none';
        const response = generateResponse(message);
        addMessage(response, 'bot');
      }, 1000 + Math.random() * 1000);
    }
    
    // Send message on button click or Enter key
    sendMessage.addEventListener('click', sendUserMessage);
    userInput.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        sendUserMessage();
      }
    });
    
    // Add message to chat
    function addMessage(text, sender) {
      const messageDiv = document.createElement('div');
      messageDiv.classList.add('message');
      messageDiv.classList.add(sender + '-message');
      messageDiv.textContent = text;
      chatMessages.appendChild(messageDiv);
      chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    // Generate response based on user input
    function generateResponse(message) {
      const lowerMessage = message.toLowerCase();
      
      // Greetings
      if (lowerMessage.includes('hello') || lowerMessage.includes('hi') || lowerMessage.includes('hey')) {
        return "Hello! How can I assist you with The Royal Hosts services today?";
      }
      
      // Services
      if (lowerMessage.includes('service') || lowerMessage.includes('what do you offer')) {
        return "We offer comprehensive event management services including corporate events, private parties, concerts, sports events, and weddings. Would you like to know more about a specific service?";
      }
      
      // Contact
      if (lowerMessage.includes('contact') || lowerMessage.includes('phone') || lowerMessage.includes('email') || lowerMessage.includes('how can i reach you?')) {
        return "You can reach us at +255 693 310 234 or email info@theroyalhosts.co.tz. Our office is located at Mdafiri St, Sinza-Dar es Salaam, Tanzania.";
      }
      
      // Pricing
      if (lowerMessage.includes('price') || lowerMessage.includes('cost') || lowerMessage.includes('how much')) {
        return "Our pricing varies based on the event type, size, and specific requirements. For a detailed quote, please contact us with your event details.";
      }
      
      // Events
      if (lowerMessage.includes('event') || lowerMessage.includes('organize')) {
        return "We'd love to help you organize your event! Could you share more details about the type of event and approximate number of guests?";
      }
      
      // Default response
      return "Thank you for your message. For more specific information, please contact our team directly at +255 693 310 234 or email info@theroyalhosts.co.tz. We're here to help make your event exceptional!";
    }
    
    // Auto-open chat after 60 seconds if not interacted with
    /* setTimeout(function() {
      if (!chatbotWindow.classList.contains('active')) {
        chatbotWindow.classList.add('active');
        if (chatMessages.children.length <= 1) {
          addMessage("Welcome to The Royal Hosts! I'm here to answer any questions you might have about our event management services.", 'bot');
        }
      }
    }, 60000); */
  });

// Lightbox functionality for gallery
document.addEventListener('DOMContentLoaded', function() {
    const lightboxLinks = document.querySelectorAll('a[data-lightbox="gallery"]');
    
    lightboxLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const imgSrc = this.getAttribute('href');
            const title = this.getAttribute('data-title');
            
            // Create lightbox elements
            const lightbox = document.createElement('div');
            lightbox.className = 'lightbox';
            lightbox.innerHTML = `
                <div class="lightbox-content">
                    <span class="lightbox-close">&times;</span>
                    <img src="${imgSrc}" alt="${title}">
                    <div class="lightbox-caption">${title}</div>
                </div>
            `;
            
            // Add lightbox to body
            document.body.appendChild(lightbox);
            
            // Show lightbox with animation
            setTimeout(() => {
                lightbox.classList.add('show');
            }, 10);
            
            const closeBtn = lightbox.querySelector('.lightbox-close');
            closeBtn.addEventListener('click', closeLightbox);
            lightbox.addEventListener('click', function(e) {
                if (e.target === lightbox) {
                    closeLightbox();
                }
            });
            
            function closeLightbox() {
                lightbox.classList.remove('show');
                setTimeout(() => {
                    document.body.removeChild(lightbox);
                }, 300);
            }
        });
    });
});

// Scroll-triggered animations
document.addEventListener('DOMContentLoaded', function() {
    const fadeSections = document.querySelectorAll('.section-fade');
    
    const fadeObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                // Optional: Stop observing after animation
                // fadeObserver.unobserve(entry.target);
            } else {
                // Optional: Remove class when out of view
                // entry.target.classList.remove('fade-in');
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    });

    // Observe all fade sections
    fadeSections.forEach(section => {
        fadeObserver.observe(section);
    });

// Optional: Staggered animation for cards within sections
    const animateCards = () => {
        const cards = document.querySelectorAll('.clientele-category, .feature-item');
        
        const cardObserver = new IntersectionObserver((entries) => {
            entries.forEach((entry, index) => {
                if (entry.isIntersecting) {
                    setTimeout(() => {
                        entry.target.style.opacity = '1';
                        entry.target.style.transform = 'translateY(0)';
                    }, index * 100);
                }
            });
        }, {
            threshold: 0.1
        });

        cards.forEach(card => {
            card.style.opacity = '0';
            card.style.transform = 'translateY(30px)';
            card.style.transition = 'all 0.6s ease-in-out';
            cardObserver.observe(card);
        });
    };

    animateCards();
});

//Auto refresh 
window.onload = function() {
  window.scrollTo({
    top: 0,
    left: 0,
    behavior: 'smooth'
  });
};

//Animation Script 
  document.addEventListener("DOMContentLoaded", () => {
    const sections = document.querySelectorAll('.section-fade');
    const observer = new IntersectionObserver((entries, obs) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          obs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });

    sections.forEach(section => observer.observe(section));
  });

//function for reading event news
  document.addEventListener('DOMContentLoaded', function() {
  const readMoreButtons = document.querySelectorAll('.read-more-btn');
  const eventsContainer = document.getElementById('events-container');
  const eventDetailView = document.getElementById('event-detail-view');
  const refreshButton = document.getElementById('refresh-button');
  const detailEventImageContainer = document.getElementById('detail-event-image-container');
  const detailEventTitle = document.getElementById('detail-event-title');
  const detailEventDescription = document.getElementById('detail-event-description');
  const detailEventDate = document.getElementById('detail-event-date');
  
  // Check if device is desktop
  function isDesktop() {
    return window.innerWidth > 991.98;
  }
  
// Show event detail view
  function showEventDetail(button) {
    if (!isDesktop()) return;
    
    console.log('Showing event detail on desktop');
    
    // Hide all events
    const eventCards = document.querySelectorAll('.event-card-container');
    eventCards.forEach(card => {
      card.style.display = 'none';
    });
    
    // Hide pagination if exists
    const pagination = document.querySelector('.pagination');
    if (pagination) {
      pagination.style.display = 'none';
    }
    
    // Hide header and page title
    document.getElementById('event-header').style.display = 'none';
    document.querySelector('.partners-title').style.display = 'none';
    
    // Populate detail view with event data
    const eventCard = button.closest('.event-card');
    const eventImage = eventCard.querySelector('.card-img-top');
    const eventTitle = eventCard.querySelector('.card-title').textContent;
    const eventDescriptionEl = eventCard.querySelector('.event-description-content');
    const eventDescription = eventDescriptionEl ? eventDescriptionEl.innerHTML : '';
    const eventDate = eventCard.querySelector('.event-date').textContent;
    
    // Clear and recreate the image container
    detailEventImageContainer.innerHTML = '';
    
    if (eventImage.src && !eventImage.classList.contains('image-placeholder')) {
   
      const img = document.createElement('img');
      img.src = eventImage.src;
      img.alt = eventTitle;
      img.className = 'event-detail-image';
      detailEventImageContainer.appendChild(img);

    } else {

      const placeholder = document.createElement('div');
      placeholder.className = 'event-detail-image image-placeholder d-flex align-items-center justify-content-center';
      placeholder.innerHTML = '<i class="fas fa-image fa-5x text-muted"></i>';
      detailEventImageContainer.appendChild(placeholder);
    }
    
    detailEventTitle.textContent = eventTitle;
    detailEventDescription.innerHTML = eventDescription;
    detailEventDate.textContent = eventDate;
    
    // Show detail view and refresh button
    eventDetailView.style.display = 'block';
    refreshButton.style.display = 'flex';
    
    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  }
  
  // Hide event detail view and show all events
  function hideEventDetail() {
    if (!isDesktop()) return;
    
    console.log('Hiding event detail, showing all events');
    
    const eventCards = document.querySelectorAll('.event-card-container');
    eventCards.forEach(card => {
      card.style.display = 'block';
    });
    
    // Show pagination if exists
    const pagination = document.querySelector('.pagination');
    if (pagination) {
      pagination.style.display = 'flex';
    }
    
    // Show header and page title
    document.getElementById('event-header').style.display = 'flex';
    document.querySelector('.partners-title').style.display = 'block';
    
    eventDetailView.style.display = 'none';
    refreshButton.style.display = 'none';

    document.getElementById('events-container').scrollIntoView({
      behavior: 'smooth'
    });
  }
  
  // Add event listeners to all Read More buttons
  readMoreButtons.forEach(function(button) {
    button.addEventListener('click', function() {
      console.log('Read More clicked, isDesktop:', isDesktop());
      if (isDesktop()) {
        showEventDetail(this);
      } else {
        const counter = this.getAttribute('data-counter');
        toggleDescription(counter);
      }
    });
  });
  
  // Add event listener to refresh button
  refreshButton.addEventListener('click', hideEventDetail);
  
  // Handle description toggle for mobile
  function toggleDescription(counter) {
    const description = document.getElementById('description-' + counter);
    const button = document.querySelector('[data-counter="' + counter + '"]');
    
    if (description.classList.contains('collapsed')) {
      description.classList.remove('collapsed');
      button.textContent = 'Read Less';
    } else {
      description.classList.add('collapsed');
      button.textContent = 'Read More';
    }
  }
  
// Check descriptions on load to hide buttons if not needed
  const descriptions = document.querySelectorAll('.event-description');
  
  descriptions.forEach(function(desc) {
    const textHeight = desc.scrollHeight;
    const button = desc.nextElementSibling.nextElementSibling;
    
    if (textHeight < 100) {
      desc.classList.remove('collapsed');
      button.style.display = 'none';
    }
  });
  
  document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape' && eventDetailView.style.display === 'block') {
      hideEventDetail();
    }
  });
});

// JavaScript for gallery section functionality
document.addEventListener('DOMContentLoaded', function() {
    const galleryReadMoreButtons = document.querySelectorAll('.read-more-btn[data-type="gallery"]');
    
    galleryReadMoreButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            const counter = this.getAttribute('data-counter');
            const description = document.getElementById('gallery-description-' + counter);
            const button = document.querySelector('[data-counter="' + counter + '"][data-type="gallery"]');
            
            if (description.classList.contains('collapsed')) {
                description.classList.remove('collapsed');
                button.textContent = 'Read Less';
            } else {
                description.classList.add('collapsed');
                button.textContent = 'Read More';
            }
        });
    });
    
    // Mobile-specific optimizations
    if ('ontouchstart' in window) {
        const downloadButtons = document.querySelectorAll('.simple-download-btn');
        downloadButtons.forEach(function(btn) {
            btn.style.opacity = '0.8';
        });
    }
});

// Download function for gallery section
function downloadImage(imageUrl, fileName) {
    const link = document.createElement('a');
    link.href = imageUrl;
    link.download = fileName + '.jpg';
    link.target = '_blank';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    trackDownload(fileName);
}

// Download tracking function
function trackDownload(imageTitle) {
    console.log('Downloaded:', imageTitle);
    showDownloadToast(imageTitle);
}

// Download confirmation toast
function showDownloadToast(imageTitle) {
    const toast = document.createElement('div');
    toast.className = 'download-toast';
    toast.innerHTML = `
        <div style="
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #d4af37;
            color: white;
            padding: 12px 20px;
            border-radius: 6px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            display: flex;
            align-items: center;
            gap: 10px;
            animation: slideIn 0.3s ease;
            max-width: 90vw;
            word-wrap: break-word;
        ">
            <i class="fas fa-check-circle"></i>
            <span>Download started: ${imageTitle}</span>
        </div>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// CSS for toast animation
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(style);


// Simple Job Notification Functionality
document.addEventListener('DOMContentLoaded', function() {
    const jobNotification = document.getElementById('jobNotification');
    const closeJobNotification = document.getElementById('closeJobNotification');
    const remindLaterBtn = document.getElementById('remindLater');
    
    if (jobNotification) {
        if (closeJobNotification) {
            closeJobNotification.addEventListener('click', function() {
                jobNotification.classList.add('hidden');
                setTimeout(() => {
                    if (jobNotification.parentNode) {
                        jobNotification.remove();
                    }
                }, 500);
                document.cookie = "job_notification_closed=true; max-age=86400; path=/";
            });
        }
        
        if (remindLaterBtn) {
            remindLaterBtn.addEventListener('click', function() {
                jobNotification.classList.add('hidden');
                setTimeout(() => {
                    if (jobNotification.parentNode) {
                        jobNotification.remove();
                    }
                }, 500);
                document.cookie = "job_notification_remind_later=true; max-age=14400; path=/";
            });
        }
        
        // Auto-hide after 10 seconds
        setTimeout(() => {
            if (jobNotification && jobNotification.parentNode) {
                jobNotification.classList.add('hidden');
                setTimeout(() => {
                    if (jobNotification && jobNotification.parentNode) {
                        jobNotification.remove();
                    }
                }, 500);
            }
        }, 10000);
    }
  
    function getCookie(name) {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return parts.pop().split(';').shift();
    }
    
    const notificationClosed = getCookie('job_notification_closed');
    const remindLater = getCookie('job_notification_remind_later');
    
    if ((notificationClosed || remindLater) && jobNotification) {
        jobNotification.remove();
    }
});

// WhatsApp Chat Button Functionality
document.addEventListener('DOMContentLoaded', function() {
    const whatsappContainer = document.getElementById('whatsappChatContainer');
    const whatsappButton = document.getElementById('whatsappChatButton');
    
    const phoneNumber = '255693310234';
    const defaultMessage = 'Hello The Royal Hosts, I would like to inquire about your services.';
    
    function toggleWhatsAppButton() {
        if (whatsappContainer.classList.contains('hidden')) {
            whatsappContainer.classList.remove('hidden');
        } else {
            whatsappContainer.classList.add('hidden');
        }
    }
    
    whatsappContainer.classList.remove('hidden');
    
    setInterval(toggleWhatsAppButton, 5000);
    
    // Handle click event
    whatsappButton.addEventListener('click', function() {
        const encodedMessage = encodeURIComponent(defaultMessage);
        
        const whatsappURL = `https://wa.me/${phoneNumber}?text=${encodedMessage}`;
        
        window.open(whatsappURL, '_blank');
        
        clearInterval(toggleInterval);
        
        whatsappContainer.classList.remove('hidden');
    });
    
    let toggleInterval = setInterval(toggleWhatsAppButton, 5000);
});



// ROYAL SHEILD SCRIPTS

// Show security modal on page load
  document.addEventListener('DOMContentLoaded', function() {
    const modal = new bootstrap.Modal(document.getElementById('securityAlertModal'));
    setTimeout(() => modal.show(), 2000);
  });

  // Emergency button animation
  const emergencyBtn = document.querySelector('.emergency-alert .btn-security');
  if (emergencyBtn) {
    setInterval(() => {
      emergencyBtn.classList.toggle('btn-security');
      emergencyBtn.classList.toggle('btn-outline-security');
    }, 1000);
  }

  // Video Section Functionality
document.addEventListener('DOMContentLoaded', function() {
  const backgroundVideo = document.querySelector('.background-video');
  const featureVideo = document.getElementById('featureVideo');
  const opacityControl = document.getElementById('videoOpacity');
  const playbackControl = document.getElementById('playbackSpeed');
  const playPauseBtn = document.querySelector('.play-pause');
  const progressBar = document.querySelector('.progress-bar');
  const videoProgress = document.querySelector('.video-progress');
  const volumeBtn = document.querySelector('.volume');
  const fullscreenBtn = document.querySelector('.fullscreen');
  
  // Animated counters
  const clientsCount = document.getElementById('clientsCount');
  const eventsSecured = document.getElementById('eventsSecured');
  const responseTime = document.getElementById('responseTime');
  
  // Video opacity control
  if (opacityControl && backgroundVideo) {
    opacityControl.addEventListener('input', function() {
      backgroundVideo.style.opacity = this.value;
    });
  }
  
  // Playback speed control
  if (playbackControl && featureVideo) {
    playbackControl.addEventListener('change', function() {
      featureVideo.playbackRate = parseFloat(this.value);
    });
  }
  
  // Custom video controls
  if (featureVideo && playPauseBtn) {
    // Play/Pause
    playPauseBtn.addEventListener('click', function() {
      if (featureVideo.paused) {
        featureVideo.play();
        this.innerHTML = '<i class="fas fa-pause"></i>';
      } else {
        featureVideo.pause();
        this.innerHTML = '<i class="fas fa-play"></i>';
      }
    });
    
    // Update play/pause button based on video state
    featureVideo.addEventListener('play', function() {
      playPauseBtn.innerHTML = '<i class="fas fa-pause"></i>';
    });
    
    featureVideo.addEventListener('pause', function() {
      playPauseBtn.innerHTML = '<i class="fas fa-play"></i>';
    });
    
    // Update progress bar
    featureVideo.addEventListener('timeupdate', function() {
      const progress = (featureVideo.currentTime / featureVideo.duration) * 100;
      progressBar.style.width = `${progress}%`;
    });
    
    // Click on progress bar to seek
    videoProgress.addEventListener('click', function(e) {
      const rect = this.getBoundingClientRect();
      const pos = (e.clientX - rect.left) / rect.width;
      featureVideo.currentTime = pos * featureVideo.duration;
    });
    
    // Volume control
    volumeBtn.addEventListener('click', function() {
      if (featureVideo.volume > 0) {
        featureVideo.volume = 0;
        this.innerHTML = '<i class="fas fa-volume-mute"></i>';
      } else {
        featureVideo.volume = 1;
        this.innerHTML = '<i class="fas fa-volume-up"></i>';
      }
    });
    
    // Fullscreen
    fullscreenBtn.addEventListener('click', function() {
      if (!document.fullscreenElement) {
        featureVideo.requestFullscreen().catch(err => {
          console.log(`Error attempting to enable fullscreen: ${err.message}`);
        });
        this.innerHTML = '<i class="fas fa-compress"></i>';
      } else {
        document.exitFullscreen();
        this.innerHTML = '<i class="fas fa-expand"></i>';
      }
    });
  }
  
  // Animated counter for stats
  function animateCounter(element, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / duration, 1);
      element.innerHTML = Math.floor(progress * (end - start) + start);
      if (progress < 1) {
        window.requestAnimationFrame(step);
      }
    };
    window.requestAnimationFrame(step);
  }
  
  // Trigger counters when section is in view
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounter(clientsCount, 0, 150, 2000);
        animateCounter(eventsSecured, 0, 500, 2000);
        animateCounter(responseTime, 0, 8, 1500);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });
  
  observer.observe(document.querySelector('.video-stats-card'));
  
  // Button actions
  document.getElementById('watchDemo')?.addEventListener('click', function() {
    featureVideo.play();
    playPauseBtn.innerHTML = '<i class="fas fa-pause"></i>';
  });
  
  document.getElementById('scheduleDemo')?.addEventListener('click', function() {
    window.location.href = '{% url "contact" %}';
  });
});

// Global prestige scroll reveals — all sections, all pages
document.addEventListener('DOMContentLoaded', function () {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const skipWithin = new Set();
  document.querySelectorAll(
    'nav, .chatbot-container, .whatsapp-chat-container, #loading-spinner, .mobile-menu-overlay, .job-notification-simple'
  ).forEach(function (el) {
    skipWithin.add(el);
  });

  function shouldSkip(el) {
    for (const parent of skipWithin) {
      if (parent.contains(el)) return true;
    }
    return el.classList.contains('no-prestige-reveal');
  }

  const revealSelectors = [
    'section',
    '.page-hero',
    'footer',
    '.page-hero + .container',
    'body > .container.mt-4',
  ];

  const seen = new Set();
  const targets = [];

  revealSelectors.forEach(function (selector) {
    document.querySelectorAll(selector).forEach(function (el) {
      if (shouldSkip(el) || seen.has(el)) return;
      seen.add(el);
      targets.push(el);
    });
  });

  targets.sort(function (a, b) {
    return (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) ? -1 : 1;
  });

  targets.forEach(function (el) {
    el.classList.add('prestige-reveal');

    var childSelectors = [
      '.service-card',
      '.event-portfolio-card',
      '.gallery-page-card',
      '.news-card-prestige',
      '.event-card',
      '.partner-item-card',
      '.stat-item',
      '.testimonial-card-prestige',
      '.about-card',
      '.contact-form-container',
    ].join(',');

    el.querySelectorAll(childSelectors).forEach(function (child, childIndex) {
      if (child.closest('nav')) return;
      child.classList.add('prestige-reveal-child');
      child.style.setProperty('--prestige-child-delay', (0.06 + childIndex * 0.08) + 's');
    });
  });

  var revealObserver = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
        }
      });
    },
    { threshold: 0.1, rootMargin: '0px 0px -40px 0px' }
  );

  targets.forEach(function (el) {
    revealObserver.observe(el);
  });

  // Hero / first block visible on load
  requestAnimationFrame(function () {
    targets.slice(0, 2).forEach(function (el) {
      var rect = el.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.92) {
        el.classList.add('is-visible');
      }
    });
  });
});