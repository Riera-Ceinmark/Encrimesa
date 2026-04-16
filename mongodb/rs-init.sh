#!/bin/bash

sleep 10
mongosh --host mongo_db:27017 <<'EOF'
const replicaSetName = "dbrs";
const desiredHost = "mongo_db:27017";
const adminUser = "siali@sialitech.com";
const hashedPassword = "$2b$12$3GKmvLoasBq5vtwWLx5Cg.xT0Yame.GqcQERzWvyfZuB5eKciT24G";

function ensureReplicaSetConfig() {
    try {
        const currentConfig = rs.conf();
        let changed = false;

        if (!currentConfig.members || currentConfig.members.length === 0) {
            currentConfig.members = [{ _id: 0, host: desiredHost, priority: 1 }];
            changed = true;
        } else {
            if (currentConfig.members[0]._id !== 0) {
                currentConfig.members[0]._id = 0;
                changed = true;
            }
            if (currentConfig.members[0].host !== desiredHost) {
                currentConfig.members[0].host = desiredHost;
                changed = true;
            }
            if (currentConfig.members[0].priority !== 1) {
                currentConfig.members[0].priority = 1;
                changed = true;
            }
            if (currentConfig.members.length > 1) {
                currentConfig.members = [currentConfig.members[0]];
                changed = true;
            }
        }

        if (currentConfig._id !== replicaSetName) {
            currentConfig._id = replicaSetName;
            changed = true;
        }

        if (changed) {
            currentConfig.version = (currentConfig.version || 1) + 1;
            rs.reconfig(currentConfig, { force: true });
        }
    } catch (error) {
        rs.initiate({
            _id: replicaSetName,
            members: [{ _id: 0, host: desiredHost, priority: 1 }]
        });
    }
}

function waitForPrimary(maxRetries = 30, waitMs = 1000) {
    for (let retry = 0; retry < maxRetries; retry++) {
        const status = rs.status();
        if (status.ok === 1 && status.myState === 1) {
            return;
        }
        sleep(waitMs);
    }
    throw new Error("MongoDB no alcanzó estado PRIMARY a tiempo");
}

ensureReplicaSetConfig();
waitForPrimary();

const relyDb = db.getSiblingDB("RELY");
relyDb.users.updateOne(
    { username: adminUser },
    {
        $setOnInsert: {
            id_user: null,
            username: adminUser,
            hashed_password: hashedPassword,
            rol: "admin",
            permissions: [],
            email_listing: [],
            first_name: "Siali",
            last_name: "Tech",
            company: "Sialitech",
            job: "Fabrica"
        }
    },
    { upsert: true }
);

rs.status();
EOF
